#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""粗略 Swift 括号配对检查: 逐字符状态机, 跳过字符串/字符/注释, 统计 () [] {}。"""
import sys, glob

def check(path):
    s = open(path, encoding="utf-8").read()
    i, n = 0, len(s)
    stack = []
    pairs = {')': '(', ']': '[', '}': '{'}
    opens = set('([{')
    line = 1
    while i < n:
        c = s[i]
        if c == '\n':
            line += 1; i += 1; continue
        # 注释
        if c == '/' and i+1 < n and s[i+1] == '/':
            while i < n and s[i] != '\n': i += 1
            continue
        if c == '/' and i+1 < n and s[i+1] == '*':
            i += 2
            while i+1 < n and not (s[i] == '*' and s[i+1] == '/'):
                if s[i] == '\n': line += 1
                i += 1
            i += 2; continue
        # 字符串
        if c == '"':
            i += 1
            while i < n and s[i] != '"':
                if s[i] == '\\': i += 1
                if i < n and s[i] == '\n': line += 1
                i += 1
            i += 1; continue
        if c == "'":
            i += 1
            while i < n and s[i] != "'":
                if s[i] == '\\': i += 1
                i += 1
            i += 1; continue
        if c in opens:
            stack.append((c, line)); i += 1; continue
        if c in pairs:
            if not stack or stack[-1][0] != pairs[c]:
                return f"line {line}: 多余的 '{c}'"
            stack.pop(); i += 1; continue
        i += 1
    if stack:
        return f"未闭合: {stack[-3:]}"
    return "OK"

bad = 0
for f in sorted(glob.glob("ZeroRunner/**/*.swift", recursive=True)):
    r = check(f)
    if r != "OK": bad += 1
    print(f.replace("\\","/").ljust(46), r)
print("---")
print("全部配对正确" if bad == 0 else f"{bad} 个文件有问题")
