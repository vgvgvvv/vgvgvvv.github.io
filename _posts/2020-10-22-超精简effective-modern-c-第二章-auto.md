---
title: 超精简Effective Modern C++ 第二章 auto
date: '2020-10-22 00:01:44'
author: ResetOTER
categories:
- C++
- 读书笔记
tags:
- Effective Mordern C++
- 读书笔记
layout: post
---

## 条款5.优先使用auto而非显示声明

- 可以少打字
- 可以防止类型不匹配导致的额外复制
- 支持跨平台，无需做平台适配
- 但是存在条款2与条款6的毛病

## 条款6.如果auto推导得不对就用显式初始化

在使用代理类的时候如果使用`auto`会导致推导结果为代理类，而不是最终我们想要的结果。

例如`vector<bool>`返回的实际上并不是`bool&`而是`std::vector<bool>::reference`

这个时候我们可以使用强制转换的方式，也可以直接使用显式初始化的方式处理
