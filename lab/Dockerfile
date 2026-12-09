FROM ubuntu:24.04
RUN apt-get update \
 && apt-get install -y --no-install-recommends openssh-server sudo python3 python3-apt \
 && rm -rf /var/lib/apt/lists/* \
 && useradd -m -s /bin/bash ansible \
 && echo 'ansible ALL=(ALL) NOPASSWD:ALL' > /etc/sudoers.d/ansible \
 && mkdir -p /run/sshd
CMD ["bash", "-c", "install -d -o ansible -g ansible -m 700 /home/ansible/.ssh && install -o ansible -g ansible -m 600 /tmp/key.pub /home/ansible/.ssh/authorized_keys && exec /usr/sbin/sshd -D -e"]
