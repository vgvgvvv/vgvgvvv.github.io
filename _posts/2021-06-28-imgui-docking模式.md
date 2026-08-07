---
title: imgui-docking模式
date: '2021-06-28 02:58:58'
author: ResetOTER
categories:
- C++
tags:
- C++开发
- imgui
layout: post
---

我们在使用imgui的时候发现窗口始终是悬浮在界面上，如何才能像unity或者其他使用imgui编写的程序一样把界面dock在上面呢？

<https://github.com/ocornut/imgui/wiki/Glossary#docking-terms>

![Docking](https://user-images.githubusercontent.com/8225057/97541627-c0dea300-19c5-11eb-9416-8bb255e189a1.png)

使用了docking功能的界面

imgui的作者已经添加了docking相关的分支，并且可以会将master内容同步到其分支上，我们可以直接拉下来其代码并且查看是如何使用的。

![](/assets/uploads/2021/06/image-8-1024x612.png)

打开demo窗口

![](/assets/uploads/2021/06/image-9-1024x893.png)

界面移动到主界面附近会出现docking的标记

在下面这个类中可看到相关代码：

![](/assets/uploads/2021/06/image-10-1024x692.png)

相关代码

这个功能非常实用。在此记录。
