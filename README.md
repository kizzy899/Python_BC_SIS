# 学生信息管理系统

这是一个按照 `python程序设计的考核作业.pdf` 要求实现的学生信息管理系统。系统包含命令行主程序、简约前端展示、测试用例和原始作业文档。

## 功能

- 添加学生
- 删除学生
- 更新学生
- 查询学生
- 列出所有学生
- 查看区块链记录
- 程序启动时自动创建创世区块
- 每次新增、更新、删除学生时追加一个新区块

## 项目结构

```text
.
├── student_information_system.py   # 命令行主程序和核心逻辑
├── docs/
│   ├── python程序设计的考核作业.pdf
│   └── students.txt                # 学生初始数据
├── web/
│   ├── index.html                  # 前端展示页
│   ├── styles.css
│   └── app.js
└── tests/
    ├── __init__.py
    └── test_student_system.py      # 单元测试
```

## 运行命令行系统

```powershell
python student_information_system.py
```

菜单如下：

```text
Student Information Management System
1. Add Student
2. Delete Student
3. Update Student
4. Get Student
5. List All Students
6. View Blockchain
7. Exit
```

程序会优先读取 `docs/students.txt`。数据支持两种格式：

```text
姓名:年龄:性别:成绩
学生ID:姓名:年龄:性别:成绩
```

## 查看前端展示

前端是静态页面，可以直接打开：

```text
web/index.html
```

为了让浏览器正常通过 `fetch` 读取 `docs/students.txt`，也可以在项目根目录启动本地静态服务：

```powershell
python -m http.server 8000
```

然后访问：

```text
http://127.0.0.1:8000/web/index.html
```

如果浏览器阻止本地文件读取，前端会自动使用内置演示数据，仍可展示学生列表和区块链操作流程。

## 运行测试

```powershell
python -m unittest discover -s tests
```

测试覆盖内容：

- 从 `students.txt` 加载无 ID 学生数据
- 添加、更新、删除学生
- 区块链记录数量变化
- 重复学生 ID 校验

## 说明

该项目不依赖第三方 Python 包，使用 Python 标准库即可运行。
