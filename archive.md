---
layout: page
title: 归档
permalink: /archive/
---
<div class="archive">
    <ul class="post-archive">
    {% for post in site.posts %}
        <li>
            <span class="post-date">{{ post.date | date: "%Y-%m-%d" }}</span>
            <a href="{{ post.url | relative_url }}">{{ post.title | escape }}</a>
        </li>
    {% endfor %}
    </ul>
</div>
