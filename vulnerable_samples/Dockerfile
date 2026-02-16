FROM ubuntu:latest

# Vulnerability 1: Running as root (default)
# Vulnerability 2: Exposing port 22 (SSH)
EXPOSE 22

# Vulnerability 3: Installing a package without version pinning and update
RUN apt-get update && apt-get install -y openssh-server

# Vulnerability 4: Hardcoded password (bad practice, checkov might flag or not, but good for AI context)
RUN echo 'root:password' | chpasswd

CMD ["/usr/sbin/sshd", "-D"]
