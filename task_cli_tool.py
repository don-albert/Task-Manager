#!/usr/bin/env python3
"""
Task Manager CLI - Command-line interface for task management
"""

import requests
import argparse
import sys
from typing import Optional
from datetime import datetime
import json

API_BASE_URL = "http://localhost:8000"

# ANSI color codes
class Colors:
    HEADER = '\033[95m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    END = '\033[0m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'

def colorize(text, color):
    """Add color to text"""
    return f"{color}{text}{Colors.END}"

def print_error(message):
    """Print error message"""
    print(colorize(f"❌ Error: {message}", Colors.RED))

def print_success(message):
    """Print success message"""
    print(colorize(f"✅ {message}", Colors.GREEN))

def print_info(message):
    """Print info message"""
    print(colorize(f"ℹ️  {message}", Colors.CYAN))

def format_priority(priority):
    """Format priority with color"""
    colors = {
        'urgent': Colors.RED,
        'high': Colors.YELLOW,
        'medium': Colors.BLUE,
        'low': Colors.CYAN
    }
    return colorize(priority.upper(), colors.get(priority, Colors.END))

def format_status(status):
    """Format status with color"""
    colors = {
        'todo': Colors.YELLOW,
        'in_progress': Colors.BLUE,
        'completed': Colors.GREEN,
        'cancelled': Colors.RED
    }
    emoji = {
        'todo': '⏳',
        'in_progress': '🔄',
        'completed': '✅',
        'cancelled': '❌'
    }
    return f"{emoji.get(status, '📝')} {colorize(status.replace('_', ' ').title(), colors.get(status, Colors.END))}"

def display_task(task, detailed=False):
    """Display a single task"""
    print(f"\n{colorize('ID:', Colors.BOLD)} {task['id']}")
    print(f"{colorize('Title:', Colors.BOLD)} {task['title']}")
    print(f"{colorize('Status:', Colors.BOLD)} {format_status(task['status'])}")
    print(f"{colorize('Priority:', Colors.BOLD)} {format_priority(task['priority'])}")
    print(f"{colorize('Category:', Colors.BOLD)} {task['category']}")
    
    if detailed:
        if task.get('description'):
            print(f"{colorize('Description:', Colors.BOLD)} {task['description']}")
        if task.get('due_date'):
            print(f"{colorize('Due Date:', Colors.BOLD)} {task['due_date']}")
        print(f"{colorize('Created:', Colors.BOLD)} {task['created_at'][:10]}")
        print(f"{colorize('Updated:', Colors.BOLD)} {task['updated_at'][:10]}")

def list_tasks(args):
    """List all tasks"""
    params = {}
    if args.status:
        params['status'] = args.status
    if args.priority:
        params['priority'] = args.priority
    if args.category:
        params['category'] = args.category
    if args.search:
        params['search'] = args.search
    
    try:
        response = requests.get(f"{API_BASE_URL}/tasks", params=params)
        response.raise_for_status()
        tasks = response.json()
        
        if not tasks:
            print_info("No tasks found")
            return
        
        print(colorize(f"\n📋 Found {len(tasks)} task(s):", Colors.HEADER))
        print("=" * 80)
        
        for task in tasks:
            display_task(task, detailed=False)
            print("-" * 80)
            
    except requests.exceptions.RequestException as e:
        print_error(f"Failed to fetch tasks: {e}")

def create_task(args):
    """Create a new task"""
    data = {
        "title": args.title,
        "priority": args.priority,
        "category": args.category
    }
    
    if args.description:
        data['description'] = args.description
    if args.due_date:
        data['due_date'] = args.due_date
    
    try:
        response = requests.post(f"{API_BASE_URL}/tasks", json=data)
        response.raise_for_status()
        task = response.json()
        
        print_success(f"Task created successfully!")
        display_task(task, detailed=True)
        
    except requests.exceptions.RequestException as e:
        print_error(f"Failed to create task: {e}")

def get_task(args):
    """Get a specific task"""
    try:
        response = requests.get(f"{API_BASE_URL}/tasks/{args.id}")
        response.raise_for_status()
        task = response.json()
        
        print(colorize("\n📝 Task Details:", Colors.HEADER))
        print("=" * 80)
        display_task(task, detailed=True)
        
    except requests.exceptions.RequestException as e:
        print_error(f"Failed to fetch task: {e}")

def update_task(args):
    """Update a task"""
    data = {}
    
    if args.title:
        data['title'] = args.title
    if args.description:
        data['description'] = args.description
    if args.priority:
        data['priority'] = args.priority
    if args.status:
        data['status'] = args.status
    if args.category:
        data['category'] = args.category
    if args.due_date:
        data['due_date'] = args.due_date
    
    if not data:
        print_error("No updates provided")
        return
    
    try:
        response = requests.put(f"{API_BASE_URL}/tasks/{args.id}", json=data)
        response.raise_for_status()
        task = response.json()
        
        print_success("Task updated successfully!")
        display_task(task, detailed=True)
        
    except requests.exceptions.RequestException as e:
        print_error(f"Failed to update task: {e}")

def delete_task(args):
    """Delete a task"""
    if not args.force:
        confirm = input(f"Are you sure you want to delete task {args.id}? (y/N): ")
        if confirm.lower() != 'y':
            print_info("Deletion cancelled")
            return
    
    try:
        response = requests.delete(f"{API_BASE_URL}/tasks/{args.id}")
        response.raise_for_status()
        
        print_success(f"Task {args.id} deleted successfully!")
        
    except requests.exceptions.RequestException as e:
        print_error(f"Failed to delete task: {e}")

def complete_task(args):
    """Mark task as completed"""
    try:
        response = requests.post(f"{API_BASE_URL}/tasks/{args.id}/complete")
        response.raise_for_status()
        
        print_success(f"Task {args.id} marked as completed! 🎉")
        
    except requests.exceptions.RequestException as e:
        print_error(f"Failed to complete task: {e}")

def start_task(args):
    """Mark task as in progress"""
    try:
        response = requests.post(f"{API_BASE_URL}/tasks/{args.id}/start")
        response.raise_for_status()
        
        print_success(f"Task {args.id} started! 🚀")
        
    except requests.exceptions.RequestException as e:
        print_error(f"Failed to start task: {e}")

def show_stats(args):
    """Show task statistics"""
    try:
        response = requests.get(f"{API_BASE_URL}/stats")
        response.raise_for_status()
        stats = response.json()
        
        print(colorize("\n📊 Task Statistics:", Colors.HEADER))
        print("=" * 80)
        print(f"\n{colorize('Total Tasks:', Colors.BOLD)} {stats['total']}")
        
        if stats['by_status']:
            print(f"\n{colorize('By Status:', Colors.BOLD)}")
            for status, count in stats['by_status'].items():
                print(f"  {format_status(status)}: {count}")
        
        if stats['by_priority']:
            print(f"\n{colorize('By Priority:', Colors.BOLD)}")
            for priority, count in stats['by_priority'].items():
                print(f"  {format_priority(priority)}: {count}")
        
        if stats['by_category']:
            print(f"\n{colorize('By Category:', Colors.BOLD)}")
            for category, count in stats['by_category'].items():
                print(f"  📁 {category}: {count}")
        
        print()
        
    except requests.exceptions.RequestException as e:
        print_error(f"Failed to fetch statistics: {e}")

def main():
    parser = argparse.ArgumentParser(
        description="Task Manager CLI - Manage your tasks from the command line",
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Available commands')
    
    # List command
    list_parser = subparsers.add_parser('list', help='List tasks')
    list_parser.add_argument('--status', choices=['todo', 'in_progress', 'completed', 'cancelled'])
    list_parser.add_argument('--priority', choices=['low', 'medium', 'high', 'urgent'])
    list_parser.add_argument('--category', help='Filter by category')
    list_parser.add_argument('--search', help='Search in title and description')
    
    # Create command
    create_parser = subparsers.add_parser('create', help='Create a new task')
    create_parser.add_argument('title', help='Task title')
    create_parser.add_argument('-d', '--description', help='Task description')
    create_parser.add_argument('-p', '--priority', choices=['low', 'medium', 'high', 'urgent'], default='medium')
    create_parser.add_argument('-c', '--category', default='general', help='Task category')
    create_parser.add_argument('--due-date', help='Due date (YYYY-MM-DD)')
    
    # Get command
    get_parser = subparsers.add_parser('get', help='Get a specific task')
    get_parser.add_argument('id', type=int, help='Task ID')
    
    # Update command
    update_parser = subparsers.add_parser('update', help='Update a task')
    update_parser.add_argument('id', type=int, help='Task ID')
    update_parser.add_argument('-t', '--title', help='New title')
    update_parser.add_argument('-d', '--description', help='New description')
    update_parser.add_argument('-p', '--priority', choices=['low', 'medium', 'high', 'urgent'])
    update_parser.add_argument('-s', '--status', choices=['todo', 'in_progress', 'completed', 'cancelled'])
    update_parser.add_argument('-c', '--category', help='New category')
    update_parser.add_argument('--due-date', help='New due date')
    
    # Delete command
    delete_parser = subparsers.add_parser('delete', help='Delete a task')
    delete_parser.add_argument('id', type=int, help='Task ID')
    delete_parser.add_argument('-f', '--force', action='store_true', help='Skip confirmation')
    
    # Complete command
    complete_parser = subparsers.add_parser('complete', help='Mark task as completed')
    complete_parser.add_argument('id', type=int, help='Task ID')
    
    # Start command
    start_parser = subparsers.add_parser('start', help='Mark task as in progress')
    start_parser.add_argument('id', type=int, help='Task ID')
    
    # Stats command
    stats_parser = subparsers.add_parser('stats', help='Show task statistics')
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return
    
    # Command routing
    commands = {
        'list': list_tasks,
        'create': create_task,
        'get': get_task,
        'update': update_task,
        'delete': delete_task,
        'complete': complete_task,
        'start': start_task,
        'stats': show_stats
    }
    
    commands[args.command](args)

if __name__ == "__main__":
    main()