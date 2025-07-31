# Security Policy

## Supported Versions

We actively maintain security for the following versions of AgentVISION:

| Version | Supported          |
| ------- | ------------------ |
| 1.x.x   | :white_check_mark: |
| < 1.0   | :x:                |

## Security Considerations

AgentVISION is an AI-powered automation system that interacts with your computer at the operating system level. This includes:

- **Screen Capture**: Takes screenshots of your desktop
- **Input Simulation**: Controls mouse and keyboard
- **File System Access**: Reads and writes files as needed
- **Network Communication**: Communicates with AI service APIs
- **Audio Processing**: May access microphone for voice commands

## Data Privacy

### Local Processing
- **Screenshots**: Processed locally and sent to AI APIs for analysis
- **Voice Commands**: Processed locally with Whisper, may be sent to APIs
- **File Operations**: Handled locally on your machine

### External API Usage
- **Claude API**: Screenshots and text prompts sent to Anthropic
- **OpenAI API**: Audio files may be sent for processing (if using cloud features)
- **No Persistent Storage**: APIs do not store your data long-term per their policies

### Data Recommendations
- **API Keys**: Store securely in environment variables or `.env` file
- **Sensitive Information**: Be aware of what's visible on screen during automation
- **Network**: Use on trusted networks when possible

## Permission Model

AgentVISION requires broad system permissions to function:

### macOS
- **Accessibility**: Required for screen capture and input simulation
- **Screen Recording**: Required for taking screenshots
- **Input Monitoring**: Required for keyboard/mouse control

### Windows
- **Administrator**: May be required for some automation features
- **User Account Control**: May prompt for automation permissions

### Linux
- **X11/Wayland**: Permissions for display server interaction
- **Input Devices**: Access to mouse and keyboard devices

## Security Best Practices

### For Users
1. **Review Code**: AgentVISION is open source - review what you're running
2. **API Keys**: Never share or commit API keys to version control
3. **Network Security**: Use on trusted networks
4. **Screen Content**: Be mindful of sensitive information during automation
5. **Regular Updates**: Keep AgentVISION and dependencies updated

### For Developers
1. **Input Validation**: All user inputs must be validated
2. **API Security**: Never log or persist API keys
3. **Error Handling**: Avoid exposing sensitive info in error messages
4. **Dependency Management**: Keep dependencies updated and reviewed
5. **Code Review**: All changes should be reviewed for security implications

## Reporting Security Vulnerabilities

We take security seriously. If you discover a security vulnerability, please follow these steps:

### DO NOT
- Create public GitHub issues for security vulnerabilities
- Discuss the vulnerability publicly until it's been addressed

### DO
1. **GitHub Security Advisory**: Open a private advisory at https://github.com/sanchez314c/agent-vision/security/advisories/new
2. **Include**:
   - Description of the vulnerability
   - Steps to reproduce
   - Potential impact
   - Suggested fix (if you have one)
3. **Wait**: Allow reasonable time for response and fix

### Response Process
1. **Acknowledgment**: Within 48 hours of report
2. **Assessment**: Validate and assess severity within 7 days  
3. **Fix Development**: Develop and test fix
4. **Disclosure**: Coordinate public disclosure after fix is released
5. **Credit**: Reporter will be credited (if desired)

## Security Architecture

### Principle of Least Privilege
- AgentVISION requests only necessary permissions
- Features can be disabled to reduce attack surface
- API access is scoped to required functionality only

### Defense in Depth
- Multiple layers of validation and error handling
- Secure defaults in configuration
- Regular dependency security updates

### Transparency
- Open source code for full transparency
- Clear documentation of permissions and data usage
- Regular security reviews of critical components

## Configuration Security

### Environment Variables
```bash
# Secure API key storage (set at least one)
ZAI_API_KEY=your-key-here
ANTHROPIC_API_KEY=your-key-here
OPENAI_API_KEY=your-key-here
# Ollama needs no key - just have it running locally
```

### Config File Security
- Config files should not contain secrets
- Use environment variables for sensitive data
- Set appropriate file permissions (600) for .env files

## Known Security Considerations

### Current Limitations
1. **Screen Content**: All visible content may be captured and processed
2. **API Transmission**: Data is sent to external APIs for processing
3. **System Access**: Broad system permissions required for automation
4. **Error Logs**: May contain sensitive information from screen captures

### Planned Improvements
- [ ] Local-only processing options
- [ ] Granular permission controls
- [ ] Enhanced data filtering before API transmission
- [ ] Audit logging of all system interactions

## Compliance

### Privacy Regulations
- **GDPR**: Be aware of data processing implications in EU
- **CCPA**: Consider privacy requirements in California
- **Local Laws**: Follow applicable privacy laws in your jurisdiction

### Enterprise Usage
For enterprise deployment:
- Review all API terms of service
- Consider data residency requirements  
- Implement appropriate access controls
- Monitor and audit system usage

## Updates and Patches

### Security Updates
- Critical security updates will be released immediately
- Security patches will be backported to supported versions
- Users will be notified of security updates via GitHub releases

### Dependency Security
- Dependencies are regularly updated for security patches
- Security vulnerabilities in dependencies are tracked and addressed
- `pip audit` or similar tools used to monitor for known vulnerabilities

## Contact

For security-related questions or concerns:
- **Security Issues**: Open a private advisory at https://github.com/sanchez314c/agent-vision/security/advisories/new
- **General Questions**: GitHub Issues (for non-sensitive topics)
- **Documentation**: See docs/ folder for additional security guidance

## Acknowledgments

We appreciate the security research community and all users who help make AgentVISION more secure.

---

**Remember**: Security is a shared responsibility. While we work to make AgentVISION secure, users must also follow best practices for their specific use cases and environments.