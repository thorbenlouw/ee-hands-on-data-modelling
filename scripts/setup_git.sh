#!/bin/bash

# Git Configuration Setup Script
echo "🔧 Setting up Git configuration..."

# Check if git is installed
if ! command -v git &> /dev/null; then
    echo "❌ Git is not installed. Please install git first."
    exit 1
fi

# Get current git config (if any)
current_name=$(git config --global user.name 2>/dev/null || echo "")
current_email=$(git config --global user.email 2>/dev/null || echo "")

echo "Current Git configuration:"
echo "  Name: ${current_name:-'Not set'}"
echo "  Email: ${current_email:-'Not set'}"
echo ""

# Prompt for user name
if [ -n "$current_name" ]; then
    read -p "Enter your name [$current_name]: " git_name
    git_name=${git_name:-$current_name}
else
    read -p "Enter your name: " git_name
fi

# Prompt for user email
if [ -n "$current_email" ]; then
    read -p "Enter your email [$current_email]: " git_email
    git_email=${git_email:-$current_email}
else
    read -p "Enter your email: " git_email
fi

# Validate inputs
if [ -z "$git_name" ] || [ -z "$git_email" ]; then
    echo "❌ Both name and email are required."
    exit 1
fi

# Set git configuration
echo "Setting Git configuration..."
git config --global user.name "$git_name"
git config --global user.email "$git_email"

# Verify configuration
echo ""
echo "✅ Git configuration updated successfully!"
echo "  Name: $(git config --global user.name)"
echo "  Email: $(git config --global user.email)"
echo ""
echo "You can now commit changes to this repository."
