#!/usr/bin/env python3
"""
WordPress to Jekyll Migration Script
Exports all posts, pages, categories, and tags from WordPress MySQL database
and converts them to Jekyll-compatible Markdown files.
"""

import subprocess
import sys
import os
import re
import json
import yaml
from pathlib import Path
from markdownify import markdownify as md
from urllib.parse import unquote, quote

# Configuration
DOCKER_COMPOSE_DIR = r"D:\Docker\WordPress"
JEKYLL_DIR = os.path.join(DOCKER_COMPOSE_DIR, "jekyll-site")
POSTS_DIR = os.path.join(JEKYLL_DIR, "_posts")
PAGES_DIR = os.path.join(JEKYLL_DIR, "_pages")
DB_USER = "wpuser"
DB_PASS = "password"
DB_NAME = "wordpress"
OLD_SITE_URL = "https://www.resetoter.cn"

def run_mysql_query(query, db=None):
    """Run a MySQL query via docker exec and return the output."""
    cmd = [
        "docker", "compose",
        "-f", os.path.join(DOCKER_COMPOSE_DIR, "docker-compose.yml"),
        "exec", "-T", "db",
        "mysql", f"-u{DB_USER}", f"-p{DB_PASS}",
        "--default-character-set=utf8mb4",
        "-N", "-B"  # silent, tab-separated
    ]
    if db:
        cmd.append(db)
    cmd.append("-e")
    cmd.append(query)

    result = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
    if result.returncode != 0:
        print(f"  MySQL error: {result.stderr}", file=sys.stderr)
    return result.stdout

def run_mysql_query_json(query, db=None):
    """Run MySQL query and return results as list of dicts using JSON output."""
    # MySQL 8.0 supports JSON_OBJECT, but easier to use tab-separated and parse
    json_query = f"SELECT JSON_ARRAYAGG(JSON_OBJECT({query})) FROM ({query.replace('SELECT', 'SELECT 1 AS _dummy,')} _t) _wt;"
    # Actually, let's use a simpler approach: output as TSV and parse
    result = run_mysql_query(query, db)
    return result

def get_posts(post_type="post"):
    """Get all published posts or pages with their categories and tags."""
    # Get posts
    posts_query = f"""
SELECT p.ID, p.post_title, p.post_name, p.post_date, p.post_content, p.post_excerpt, p.post_modified,
       u.display_name AS author
FROM wp_posts p
LEFT JOIN wp_users u ON p.post_author = u.ID
WHERE p.post_status = 'publish' AND p.post_type = '{post_type}'
ORDER BY p.post_date ASC
"""
    output = run_mysql_query(posts_query, DB_NAME)
    posts = []
    for line in output.strip().split('\n'):
        if not line.strip():
            continue
        parts = line.split('\t')
        if len(parts) < 7:
            continue
        posts.append({
            'ID': parts[0],
            'post_title': parts[1],
            'post_name': parts[2],
            'post_date': parts[3],
            'post_content': parts[4],
            'post_excerpt': parts[5],
            'post_modified': parts[6],
            'author': parts[7] if len(parts) > 7 else 'resetoter'
        })
    return posts

def get_post_terms(post_id):
    """Get categories and tags for a post."""
    terms_query = f"""
SELECT t.name, tt.taxonomy
FROM wp_term_relationships tr
JOIN wp_term_taxonomy tt ON tr.term_taxonomy_id = tt.term_taxonomy_id
JOIN wp_terms t ON tt.term_id = t.term_id
WHERE tr.object_id = {post_id}
AND tt.taxonomy IN ('category', 'post_tag')
"""
    output = run_mysql_query(terms_query, DB_NAME)
    categories = []
    tags = []
    for line in output.strip().split('\n'):
        if not line.strip():
            continue
        parts = line.split('\t')
        if len(parts) < 2:
            continue
        name, taxonomy = parts[0], parts[1]
        if taxonomy == 'category':
            categories.append(name)
        elif taxonomy == 'post_tag':
            tags.append(name)
    return categories, tags

def clean_wp_content(html_content):
    """Clean WordPress block editor comments and normalize HTML."""
    # Remove WordPress block comments (both opening and closing)
    content = re.sub(r'<!--\s*/?wp:[^>]*?-->', '', html_content)

    # Remove other HTML comments
    content = re.sub(r'<!--[^>]*?-->', '', content)

    # Remove empty paragraphs and divs
    content = re.sub(r'<p>\s*</p>', '', content)
    content = re.sub(r'<div[^>]*>\s*</div>', '', content)

    # Fix WordPress gallery shortcodes
    content = re.sub(r'\[gallery[^\]]*\]', '', content)

    # Fix caption shortcodes
    content = re.sub(r'\[caption[^\]]*\](.*?)(\[/caption\])', r'\1', content, flags=re.DOTALL)

    # Fix other common shortcodes - just remove them
    content = re.sub(r'\[/[a-z_-]+\]', '', content)
    content = re.sub(r'\[[a-z_-]+[^\]]*\]', '', content)

    # Normalize whitespace - collapse multiple newlines
    content = re.sub(r'\n{3,}', '\n\n', content)

    # Remove literal \n that markdownify might produce
    content = content.replace('\\n', '\n')

    return content.strip()

def convert_to_markdown(html_content):
    """Convert HTML to Markdown."""
    # First clean WordPress-specific content
    content = clean_wp_content(html_content)

    # Convert to markdown
    markdown = md(content, heading_style="ATX", bullets="-", code_language="", strip=['div', 'span'])

    # Remove literal \n strings that appear as text
    markdown = markdown.replace('\\n', '\n')

    # Clean up excessive blank lines
    markdown = re.sub(r'\n{4,}', '\n\n\n', markdown)

    # Remove leading/trailing whitespace from each line
    lines = [line.rstrip() for line in markdown.split('\n')]
    markdown = '\n'.join(lines)

    # Collapse multiple blank lines
    markdown = re.sub(r'\n{3,}', '\n\n\n', markdown)

    # Fix HTML entities
    markdown = markdown.replace('&amp;', '&')
    markdown = markdown.replace('&#038;', '&')
    markdown = markdown.replace('&lt;', '<')
    markdown = markdown.replace('&gt;', '>')
    markdown = markdown.replace('&quot;', '"')
    markdown = markdown.replace('&#039;', "'")
    markdown = markdown.replace('&nbsp;', ' ')

    return markdown.strip()

def rewrite_image_urls(markdown_content):
    """Rewrite local WordPress image URLs to Jekyll assets paths."""
    # Rewrite https://www.resetoter.cn/wp-content/uploads/... to /assets/uploads/...
    content = re.sub(
        r'https?://www\.resetoter\.cn/wp-content/uploads/',
        '/assets/uploads/',
        markdown_content
    )
    # Also handle http variant
    content = re.sub(
        r'http://www\.resetoter\.cn/wp-content/uploads/',
        '/assets/uploads/',
        content
    )
    return content

def sanitize_filename(name):
    """Create a safe filename from a post name/title."""
    # Decode URL-encoded characters
    name = unquote(name)
    # Replace spaces and special chars
    name = re.sub(r'[^\w\u4e00-\u9fff\-]', '-', name)
    name = re.sub(r'-+', '-', name)
    name = name.strip('-')
    # If the name is too long, truncate
    if len(name) > 80:
        name = name[:80].rsplit('-', 1)[0]
    return name if name else 'untitled'

def format_date(date_str):
    """Format WordPress date to YYYY-MM-DD."""
    # WordPress date format: 2025-12-08 00:06:35
    return date_str.split(' ')[0] if date_str else ''

def create_post_file(post, categories, tags, is_page=False):
    """Create a Jekyll Markdown file for a post or page."""
    date = format_date(post['post_date'])
    title = post['post_title'].replace('&amp;', '&').replace('&#038;', '&')

    # Convert content
    markdown_content = convert_to_markdown(post['post_content'])
    markdown_content = rewrite_image_urls(markdown_content)

    # Build front matter
    front_matter = {
        'title': title,
        'date': post['post_date'],
        'author': post.get('author', 'resetoter'),
        'categories': categories if categories else None,
        'tags': tags if tags else None,
        'layout': 'page' if is_page else 'post',
    }

    if post.get('post_excerpt') and post['post_excerpt'].strip():
        front_matter['excerpt'] = post['post_excerpt']

    if is_page:
        front_matter['permalink'] = f"/{sanitize_filename(post['post_name'])}/"

    # Remove None values
    front_matter = {k: v for k, v in front_matter.items() if v is not None}

    # Generate filename
    if is_page:
        slug = sanitize_filename(post['post_name'])
        filename = f"{slug}.md"
        filepath = os.path.join(PAGES_DIR, filename)
    else:
        slug = sanitize_filename(post['post_name'])
        filename = f"{date}-{slug}.md"
        filepath = os.path.join(POSTS_DIR, filename)

    # Write file
    with open(filepath, 'w', encoding='utf-8') as f:
        # Write front matter
        f.write('---\n')
        yaml.dump(front_matter, f, allow_unicode=True, default_flow_style=False, sort_keys=False)
        f.write('---\n\n')
        # Write content
        f.write(markdown_content)
        f.write('\n')

    return filepath

def main():
    print("=" * 60)
    print("WordPress to Jekyll Migration Script")
    print("=" * 60)

    # Ensure directories exist
    os.makedirs(POSTS_DIR, exist_ok=True)
    os.makedirs(PAGES_DIR, exist_ok=True)

    # Migrate posts
    print("\n[1/3] Exporting posts...")
    posts = get_posts("post")
    print(f"  Found {len(posts)} published posts")

    success_count = 0
    for i, post in enumerate(posts, 1):
        try:
            post_id = post['ID']
            categories, tags = get_post_terms(post_id)
            filepath = create_post_file(post, categories, tags, is_page=False)
            title = post['post_title'][:40]
            print(f"  [{i}/{len(posts)}] {title} -> {os.path.basename(filepath)}")
            success_count += 1
        except Exception as e:
            print(f"  [{i}/{len(posts)}] ERROR: {e}", file=sys.stderr)

    print(f"  Posts migrated: {success_count}/{len(posts)}")

    # Migrate pages
    print("\n[2/3] Exporting pages...")
    pages = get_posts("page")
    print(f"  Found {len(pages)} published pages")

    for i, page in enumerate(pages, 1):
        try:
            categories, tags = get_post_terms(page['ID'])
            filepath = create_post_file(page, categories, tags, is_page=True)
            title = page['post_title'][:40]
            print(f"  [{i}/{len(pages)}] {title} -> {os.path.basename(filepath)}")
        except Exception as e:
            print(f"  [{i}/{len(pages)}] ERROR: {e}", file=sys.stderr)

    # Summary
    print("\n[3/3] Migration complete!")
    print(f"  Posts: {success_count} files in _posts/")
    print(f"  Pages: {len(pages)} files in _pages/")
    print(f"\n  Output directory: {JEKYLL_DIR}")

if __name__ == "__main__":
    main()
