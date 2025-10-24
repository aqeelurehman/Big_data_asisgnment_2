import os
import subprocess

def import_env_vars(file_path=".env"):
    if not os.path.isfile(file_path):
        return
    with open(file_path, "r") as env_file:
        for entry in env_file:
            entry = entry.strip()
            if not entry or entry.startswith("#"):
                continue
            if "=" in entry:
                key, value = entry.split("=", 1)
                os.environ.setdefault(key.strip(), value.strip())

import_env_vars()

DOCKER_CONTAINER = os.getenv("CONTAINER_NAME", "hadoop")
HDFS_FILE = os.getenv("HDFS_PATH", "/user/root/students.csv")

def run_cmd(command, data=None):
    return subprocess.run(
        command,
        shell=True,
        input=data,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE
    )

students = [
    ["1", "Aqeel", "20"],
    ["2", "Mahad", "21"],
    ["3", "Ahmad", "22"]
]

def make_csv(records):
    header = "id,name,age"
    body = ["{}, {}, {}".format(*rec).replace(", ", ",") for rec in records]
    return "\n".join([header] + body) + "\n"

csv_bytes = make_csv(students).encode()
run_cmd(f'docker exec -i {DOCKER_CONTAINER} bash -c "cat > /tmp/students.csv"', data=csv_bytes)
run_cmd(f'docker exec {DOCKER_CONTAINER} hadoop fs -mkdir -p $(dirname {HDFS_FILE})')
run_cmd(f'docker exec {DOCKER_CONTAINER} hadoop fs -put -f /tmp/students.csv {HDFS_FILE}')
result = run_cmd(f'docker exec {DOCKER_CONTAINER} hadoop fs -cat {HDFS_FILE}')

print("Initial data:")
print(result.stdout.decode() or result.stderr.decode())

for idx, rec in enumerate(students):
    if rec[0] == "2":
        students[idx] = ["2", "Ali", "22"]
        break

csv_bytes = make_csv(students).encode()
run_cmd(f'docker exec -i {DOCKER_CONTAINER} bash -c "cat > /tmp/students.csv"', data=csv_bytes)
run_cmd(f'docker exec {DOCKER_CONTAINER} hadoop fs -put -f /tmp/students.csv {HDFS_FILE}')
result = run_cmd(f'docker exec {DOCKER_CONTAINER} hadoop fs -cat {HDFS_FILE}')

print("After update:")
print(result.stdout.decode() or result.stderr.decode())

students = [rec for rec in students if rec[0] != "1"]
csv_bytes = make_csv(students).encode()
run_cmd(f'docker exec -i {DOCKER_CONTAINER} bash -c "cat > /tmp/students.csv"', data=csv_bytes)
run_cmd(f'docker exec {DOCKER_CONTAINER} hadoop fs -put -f /tmp/students.csv {HDFS_FILE}')
result = run_cmd(f'docker exec {DOCKER_CONTAINER} hadoop fs -cat {HDFS_FILE}')

print("After delete:")
print(result.stdout.decode() or result.stderr.decode())