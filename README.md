# SSH Honeypot

A Python-based SSH honeypot system designed to detect and study brute-force attack attempts by simulating a vulnerable SSH service. This tool provides attackers with a convincing shell environment while logging their activities for security analysis.

## Overview

This honeypot creates a decoy SSH server that monitors connection attempts and grants access after detecting brute-force behavior. Once connected, attackers interact with a simulated file system, allowing researchers to observe attack patterns and techniques in a controlled environment.

## Features

- **Brute-Force Detection**: Automatically tracks authentication attempts and grants access after a threshold is reached
- **Username Validation**: Validates connection attempts against a configurable list of usernames
- **SSH Protocol Implementation**: Full SSH server implementation that communicates with standard SSH clients
- **Simulated File System**: In-memory file system with basic command support
- **Connection Management**: Automatic timeout for idle connections (60 seconds)
- **Attack Logging**: Records all attacker activities for analysis

## Requirements

- Python 3.5 or later
- Standard Python libraries only (no external dependencies required)

## Installation

```bash
git clone https://github.com/yourusername/ssh-honeypot.git
cd ssh-honeypot
```

## Setup

Create a `usernames.txt` file with common usernames (one per line):

```bash
cat > usernames.txt << EOF
root
admin
user
john
test
guest
oracle
backup
www-data
ftpuser
EOF
```

You can customize this list with additional usernames commonly targeted by attackers.

## Usage

Start the honeypot server on a specified port:

```bash
python honeypot.py -p [port]
```

**Arguments:**
- `-p`: Port number for the SSH server to bind to (default SSH port is 22, but any port can be used)

**Example:**
```bash
python honeypot.py -p 2222
```

## How It Works

### 1. Brute-Force Detection
The honeypot monitors SSH authentication attempts for each username. After 5 failed attempts for a specific user, the system grants shell access regardless of the password provided. This simulates a vulnerable system that an attacker has successfully compromised.

**Username Validation:**
The honeypot uses `usernames.txt` to validate authentication attempts against a list of allowed usernames. This file contains common usernames that attackers typically target, making the honeypot more realistic.

**usernames.txt format:**
```
root
admin
user
john
test
guest
oracle
```

**Testing with SSH client:**
```bash
ssh -p 2222 john@localhost
```

The honeypot only tracks attempts for usernames present in `usernames.txt`, ignoring connection attempts with invalid usernames.

### 2. Shell Environment
Once access is granted, the attacker sees a realistic shell prompt:
```
john@honeypot:/$
```

The system maintains idle timeout monitoring - connections are automatically terminated after 60 seconds of inactivity.

### 3. File System Commands

The honeypot supports the following commands:

| Command | Description |
|---------|-------------|
| `ls` | Lists all files in the current directory |
| `echo "XXXX" > file.txt` | Creates a text file with specified content |
| `cat file.txt` | Displays the contents of a file |
| `cp source.txt dest.txt` | Copies a file to a new location |

**File Requirements:**
- All files must use `.txt` extension
- Files without extensions or with other extensions return "unknown file extension" error
- Operations on non-existent files return "file not found" error

## Example Session

```bash
john@honeypot:/$ ls
john@honeypot:/$ echo "this is a sample content" > source.txt
john@honeypot:/$ ls
source.txt
john@honeypot:/$ cat source.txt
this is a sample content
john@honeypot:/$ cp source.txt destination.txt
john@honeypot:/$ ls
source.txt destination.txt
john@honeypot:/$ cat destination.txt
this is a sample content
john@honeypot:/$ cat foo.txt
File foo.txt not found
john@honeypot:/$ cat foo
Unknown file extension
```

## Testing

1. Start the honeypot server in one terminal:
   ```bash
   python honeypot.py -p 2222
   ```

2. In another terminal, attempt SSH connections using usernames from `usernames.txt`:
   ```bash
   ssh -p 2222 root@localhost
   # or
   ssh -p 2222 admin@localhost
   ```

3. Make 5+ connection attempts with the same username to trigger access grant

4. Interact with the simulated shell environment

**Note:** Connection attempts with usernames not in `usernames.txt` will be ignored by the honeypot.

## Security Considerations

**Important**: This is a honeypot system intended for research and educational purposes. Consider the following:

- Run in isolated environments (VMs, containers, or segregated networks)
- Never deploy on production systems or networks
- Be aware of legal implications when deploying honeypots
- Monitor and log all activities for security analysis
- Implement proper network segmentation

## Project Structure

```
ssh-honeypot/
├── honeypot.py          # Main honeypot implementation
├── usernames.txt        # List of valid usernames for authentication attempts
├── explanation.txt      # Implementation approach and resources
└── README.md           # This file
```

## Technical Details

- Implements SSH protocol handling for client communication
- In-memory file system - no actual files are created on disk
- Per-user attempt tracking for brute-force detection
- Username validation against `usernames.txt` for realistic behavior
- Session management with automatic cleanup

## Future Enhancements

- [ ] Support for additional shell commands
- [ ] Enhanced logging and attack analysis
- [ ] Multi-user concurrent connection handling
- [ ] Integration with SIEM systems
- [ ] Configurable brute-force thresholds
- [ ] Directory navigation support

