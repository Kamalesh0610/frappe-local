# Contributing to Frappe ERPNext Desktop

Thank you for your interest in contributing! This document provides guidelines and instructions for contributing to the project.

## Table of Contents

- [Code of Conduct](#code-of-conduct)
- [Getting Started](#getting-started)
- [Development Setup](#development-setup)
- [How to Contribute](#how-to-contribute)
- [Coding Standards](#coding-standards)
- [Testing](#testing)
- [Pull Request Process](#pull-request-process)
- [Reporting Bugs](#reporting-bugs)
- [Suggesting Enhancements](#suggesting-enhancements)

## Code of Conduct

This project follows a Code of Conduct. By participating, you are expected to:

- Be respectful and inclusive
- Welcome newcomers
- Accept constructive criticism
- Focus on what's best for the community
- Show empathy towards others

## Getting Started

### Prerequisites

- Windows 10/11 (64-bit)
- Node.js 18.x or higher
- Git
- Basic knowledge of:
  - JavaScript/Node.js
  - Electron
  - Python
  - Frappe Framework (helpful)

### Development Setup

1. **Fork the repository**

2. **Clone your fork**
   ```bash
   git clone https://github.com/YOUR_USERNAME/frappe-erp-desktop.git
   cd frappe-erp-desktop
   ```

3. **Run setup script**
   ```bash
   python scripts/setup.py
   ```

4. **Install dependencies**
   ```bash
   cd electron-app
   yarn install
   ```

5. **Download runtimes** (see resources/README.md)

6. **Setup Frappe bench** (see docs/DEPLOYMENT.md)

## How to Contribute

### Types of Contributions

We welcome:

- **Bug fixes**: Fix reported issues
- **Features**: Add new functionality
- **Documentation**: Improve or add docs
- **Testing**: Write or improve tests
- **Performance**: Optimize existing code
- **UI/UX**: Improve user interface
- **Translations**: Add language support

### Contribution Workflow

1. **Create an issue** (if one doesn't exist)
   - Describe the bug or feature
   - Get feedback from maintainers

2. **Create a branch**
   ```bash
   git checkout -b feature/your-feature-name
   # or
   git checkout -b fix/bug-description
   ```

3. **Make your changes**
   - Follow coding standards
   - Write clear commit messages
   - Add tests if applicable

4. **Test thoroughly**
   - Test on Windows 10 and 11
   - Verify all services start correctly
   - Check for memory leaks

5. **Commit your changes**
   ```bash
   git add .
   git commit -m "feat: add feature description"
   ```

6. **Push to your fork**
   ```bash
   git push origin feature/your-feature-name
   ```

7. **Create a Pull Request**

## Coding Standards

### JavaScript/Node.js

- Use ES6+ features
- Use `const` and `let`, avoid `var`
- Use async/await over callbacks
- Use meaningful variable names
- Add comments for complex logic

**Example:**
```javascript
// Good
const userName = await getUserName();

// Bad
var x = getUserName();
```

### Python

- Follow PEP 8 style guide
- Use type hints where applicable
- Write docstrings for functions
- Use meaningful variable names

**Example:**
```python
# Good
def get_user_name(user_id: int) -> str:
    """Retrieve username for given user ID."""
    return database.query(user_id).name

# Bad
def gun(u):
    return db.q(u).n
```

### File Organization

- Keep files focused and single-purpose
- Use descriptive file names
- Group related functionality
- Avoid files larger than 500 lines

### Commit Messages

Follow conventional commits:

```
feat: add feature X
fix: resolve issue with Y
docs: update documentation for Z
style: format code
refactor: restructure component A
test: add tests for B
chore: update dependencies
```

## Testing

### Manual Testing

**Required tests before PR:**

1. **Fresh Install**
   - Test on clean Windows VM
   - Verify all services start
   - Check UI loads correctly

2. **Service Management**
   - Start/stop services
   - Restart functionality
   - Service failure recovery

3. **Core Features**
   - Login/logout
   - Create records
   - Backup/restore

4. **Edge Cases**
   - Port conflicts
   - Low disk space
   - Network disconnection

### Automated Testing

```bash
# Run linter
cd electron-app
yarn lint

# Run unit tests (when available)
yarn test
```

### Performance Testing

- Monitor memory usage (Task Manager)
- Check startup time (< 30 seconds)
- Verify responsiveness
- Test with multiple users (if applicable)

## Pull Request Process

### Before Submitting

- [ ] Code follows project style
- [ ] All tests pass
- [ ] Documentation updated
- [ ] No console errors
- [ ] Tested on Windows 10 and 11
- [ ] Commit messages follow convention
- [ ] PR description is clear

### PR Description Template

```markdown
## Description
Brief description of changes

## Type of Change
- [ ] Bug fix
- [ ] New feature
- [ ] Documentation update
- [ ] Performance improvement
- [ ] Code refactoring

## Testing
Describe testing performed:
- Windows 10: [tested/not tested]
- Windows 11: [tested/not tested]
- Fresh install: [tested/not tested]

## Screenshots (if applicable)
Add screenshots for UI changes

## Checklist
- [ ] Code follows style guidelines
- [ ] Self-reviewed code
- [ ] Commented complex code
- [ ] Updated documentation
- [ ] No new warnings
- [ ] Added tests (if applicable)

## Related Issues
Closes #123
```

### Review Process

1. **Automated checks** run first
2. **Maintainer review** (1-3 days)
3. **Feedback** addressed
4. **Approval** and merge

### After Merge

- PR will be merged to `main` branch
- Included in next release
- Added to CHANGELOG
- Credit in release notes

## Reporting Bugs

### Before Reporting

1. **Search existing issues**
2. **Test on latest version**
3. **Check documentation**

### Bug Report Template

```markdown
**Describe the bug**
Clear description of the bug

**To Reproduce**
1. Go to '...'
2. Click on '...'
3. See error

**Expected behavior**
What should happen

**Screenshots**
Add screenshots if applicable

**Environment:**
 - OS: [e.g., Windows 10 21H2]
 - App Version: [e.g., 1.0.0]
 - RAM: [e.g., 8GB]
 - Disk Space: [e.g., 10GB free]

**Logs**
Attach logs from resources/logs/

**Additional context**
Any other relevant information
```

## Suggesting Enhancements

### Enhancement Request Template

```markdown
**Feature Description**
Clear description of the feature

**Problem it Solves**
What problem does this solve?

**Proposed Solution**
How would you implement it?

**Alternatives Considered**
Other solutions you thought about

**Additional Context**
Any other relevant information
```

## Development Guidelines

### Working with Services

- Always handle service failures gracefully
- Implement health checks
- Log all service events
- Provide user feedback

### Working with Electron

- Keep main process lightweight
- Use IPC for communication
- Maintain security boundaries
- Handle window lifecycle properly

### Working with Frappe

- Follow Frappe conventions
- Test with actual Frappe bench
- Document Frappe-specific code
- Consider offline scenarios

### Error Handling

```javascript
// Good - Specific error handling
try {
  await startService();
} catch (error) {
  if (error.code === 'EADDRINUSE') {
    showPortConflictDialog();
  } else {
    logger.error('Service start failed', error);
    showGenericError();
  }
}

// Bad - Generic handling
try {
  await startService();
} catch (e) {
  console.log('Error');
}
```

## Documentation

### Documentation Standards

- Use clear, concise language
- Include code examples
- Add screenshots for UI
- Update CHANGELOG
- Keep README current

### Documentation Locations

- **README.md**: Project overview
- **docs/ARCHITECTURE.md**: System design
- **docs/DEPLOYMENT.md**: Build process
- **docs/USER_GUIDE.md**: End-user docs
- **docs/LIMITATIONS.md**: Known issues
- **Code comments**: Complex logic

## Questions?

If you have questions:

1. Check existing documentation
2. Search closed issues
3. Ask in GitHub Discussions
4. Contact maintainers

## License

By contributing, you agree that your contributions will be licensed under the MIT License.

---

**Thank you for contributing to Frappe ERPNext Desktop!** 🎉
