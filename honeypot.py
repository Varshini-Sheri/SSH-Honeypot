import paramiko
from paramiko import ServerInterface, AUTH_FAILED, AUTH_SUCCESSFUL
import socket
import argparse
import time

file_system = {}

class HoneypotServer(ServerInterface):
    """
    A custom SSH server implementation using Paramiko.
    """
    def __init__(self, allowed_users):
        self.authenticated = False
        self.allowed_users = allowed_users
        self.attempts_per_session = 0

    def check_auth_password(self, username, password):
        """
        Handle password authentication within a single session.
        """
        self.attempts_per_session += 1
        print(f"Password attempt #{self.attempts_per_session} for {username}")

        if username not in self.allowed_users:
            print("Access denied: User not in allowed list.")
            return AUTH_FAILED

        if self.attempts_per_session > 5:  # Grant access after 5 failed attempts
            print("Access granted after brute force attempts.")
            self.authenticated = True
            return AUTH_SUCCESSFUL
        else:
            print("Login failed.")
            return AUTH_FAILED

    def get_allowed_auths(self, username):
        """
        Specify allowed authentication methods.
        """
        return "password"

    def check_channel_request(self, kind, chanid):
        """
        Handle channel requests (e.g., shell access).
        """
        if kind == "session":
            return paramiko.OPEN_SUCCEEDED
        return paramiko.OPEN_FAILED_ADMINISTRATIVELY_PROHIBITED

    def check_channel_shell_request(self, channel):
        """
        Grant shell access.
        """
        return True


def start_honeypot(port):
    """
    Start the SSH honeypot server using Paramiko.
    """
    # Loading allowed usernames from file
    try:
        with open("usernames.txt", "r") as f:
            allowed_users = [line.strip() for line in f.readlines()]
    except FileNotFoundError:
        print("[!] Error: usernames.txt file not found.")
        return

    host_key = paramiko.RSAKey.generate(2048)
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_socket.bind(("0.0.0.0", port))
    server_socket.listen(5)

    print(f"[*] Honeypot running on port {port}")

    while True:
        client_socket, addr = server_socket.accept()
        print(f"[*] Connection received from {addr}")

        transport = paramiko.Transport(client_socket)
        transport.add_server_key(host_key)

        server = HoneypotServer(allowed_users)
        transport.start_server(server=server)

        try:
            channel = transport.accept(30) 
            if channel is None:
                print("[!] No channel requested. Closing connection.")
                transport.close()
                continue

            # Retrieve username from the transport
            username = transport.get_username()
            if not username:
                print("[!] Error: Unable to retrieve username.")
                transport.close()
                continue

            shell_prompt = f"{username}@honeypot:/$ "

            channel.send(f"Welcome to the honeypot!\n".encode())

            # Record the start time of the session
            last_activity = time.time()

            while True:
                # Check for idle timeout
                if time.time() - last_activity > 60:  # 60 seconds idle timeout
                    channel.send(b"Connection timed out due to inactivity.\n")
                    break

                # Send shell prompt
                channel.send(shell_prompt.encode())
                command = channel.recv(1024).decode().strip()

                if not command:
                    continue  # Skip empty commands

                # Update last activity time
                last_activity = time.time()

                # Handle commands
                if command == "exit":
                    channel.send("Goodbye!\n".encode())
                    break
                elif command.startswith("ls"):
                    files = " ".join(file_system.keys()) or "No files found."
                    channel.send(f"{files}\n".encode())
                elif command.startswith("echo"):
                    try:
                        parts = command.split(">")
                        content = parts[0].split('"')[1]
                        filename = parts[1].strip()
                        if not "." in filename:
                            raise ValueError("Unknown file extension")
                        file_system[filename] = content
                        channel.send(b"File created successfully.\n")
                    except Exception as e:
                        channel.send(f"Error: {str(e)}\n".encode())
                elif command.startswith("cat"):
                    parts = command.split(" ")
                    if len(parts) < 2:
                        channel.send(b"Usage: cat <filename>\n")
                        continue
                    filename = parts[1]
                    if "." not in filename:
                        channel.send(b"Unknown file extension\n")
                    elif filename not in file_system:
                        channel.send(f"File {filename} not found.\n".encode())
                    else:
                        channel.send(f"{file_system[filename]}\n".encode())
                elif command.startswith("cp"):
                    parts = command.split(" ")
                    if len(parts) < 3:
                        channel.send(b"Usage: cp <source> <destination>\n")
                        continue
                    src, dest = parts[1], parts[2]
                    if src not in file_system:
                        channel.send(f"File {src} not found.\n".encode())
                    elif "." not in dest:
                        channel.send(b"Unknown file extension\n")
                    else:
                        file_system[dest] = file_system[src]
                        channel.send(b"File copied successfully.\n")
                else:
                    channel.send(b"Unknown command.\n")
            channel.close()
        except Exception as e:
            print(f"[!] Error handling client: {e}")
        finally:
            transport.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run a simple SSH honeypot server.")
    parser.add_argument("-p", "--port", type=int, required=True, help="Port to run the honeypot server on.")
    args = parser.parse_args()

    start_honeypot(args.port)
