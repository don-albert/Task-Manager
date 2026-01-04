# 📝 Task Manager CLI & API

A full-stack task management system with a RESTful API backend and a powerful command-line interface.

## 🚀 Quick Start

### Installation

1. **Install dependencies:**
```bash
pip install -r requirements.txt
```

2. **Start the API server:**
```bash
python api.py
```

3. **Use the CLI** (in a new terminal):
```bash
python task_cli.py --help
```

## 📡 CLI Usage

### Create a Task
```bash
python task_cli.py create "Fix bug in login system"
python task_cli.py create "Deploy to production" -d "Deploy version 2.0" -p urgent
```

### List Tasks
```bash
python task_cli.py list
python task_cli.py list --status todo --priority urgent
```

### Update a Task
```bash
python task_cli.py update 1 -t "New title" -p high
```

### Quick Actions
```bash
python task_cli.py complete 1
python task_cli.py start 1
python task_cli.py stats
```

## 🎨 Features

- RESTful API with FastAPI
- Beautiful CLI with colored output
- Priority levels: low, medium, high, urgent
- Status tracking: todo, in_progress, completed, cancelled
- Advanced filtering and search
- Statistics dashboard
- Persistent JSON storage

---

**Built with ❤️ for developers who love the terminal**
