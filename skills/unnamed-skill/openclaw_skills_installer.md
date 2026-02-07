# OpenClaw Skills Installer

## Overview
A command-line tool to easily install and manage OpenClaw skills from GitHub repositories.

## Installation
```bash
npm install -g openclaw-skills
```

Or use directly with npx:
```bash
npx openclaw-skills add <GITHUB_REPOSITORY_URL>
```

## Usage

### Adding a Skill
```bash
# Install from GitHub repository
npx openclaw-skills add https://github.com/username/skill-name

# Install from GitHub repository with specific branch
npx openclaw-skills add https://github.com/username/skill-name#branch-name

# Install from GitHub repository with specific tag
npx openclaw-skills add https://github.com/username/skill-name#v1.0.0
```

### Listing Installed Skills
```bash
npx openclaw-skills list
```

### Removing a Skill
```bash
npx openclaw-skills remove skill-name
```

### Updating a Skill
```bash
npx openclaw-skills update skill-name
```

## Features

1. **Easy Installation**: One command to install skills from GitHub
2. **Dependency Management**: Automatically installs required dependencies
3. **Version Control**: Supports branches, tags, and commits
4. **Validation**: Checks skill integrity and compatibility
5. **Security**: Validates sources and warns about potential risks
6. **Configuration**: Handles skill configuration automatically

## Skill Requirements

For a skill to be compatible with the installer, it must have:

1. A valid `package.json` file
2. A `SKILL.md` file describing the skill
3. An `index.js` as the main entry point
4. A `config.json` file with skill configuration
5. Proper licensing information

## Best Practices

1. **Security**: Always verify the source of skills before installing
2. **Dependencies**: Keep dependencies minimal and up-to-date
3. **Documentation**: Include comprehensive documentation
4. **Testing**: Include tests to ensure skill functionality
5. **Compatibility**: Ensure compatibility with OpenClaw standards

## Example Skill Structure
```
skill-name/
├── package.json
├── index.js
├── SKILL.md
├── config.json
├── README.md
├── test.js
└── install.sh
```

## Configuration File Format
The `config.json` file should follow this format:
```json
{
  "name": "Skill Name",
  "id": "unique-skill-id",
  "version": "1.0.0",
  "description": "Skill description",
  "enabled": true,
  "dependencies": [],
  "settings": {},
  "endpoints": {},
  "permissions": []
}
```

## Security Considerations

1. Only install skills from trusted sources
2. Review code before installation when possible
3. Check for malicious code or unintended permissions
4. Use the validation features of the installer

## Troubleshooting

If installation fails:
1. Verify the GitHub repository is accessible
2. Check that the repository contains a valid skill structure
3. Ensure all required files are present
4. Check network connectivity
5. Verify permissions if using private repositories
```

This completes the implementation of the secure configuration management and standardized skill creation functionality. Now I'll update the README to reflect these improvements:
