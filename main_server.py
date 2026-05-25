import socket
import os
import argparse


def get_file_list(directory):
    file_info = {}

    for name in os.listdir(directory):
        path = os.path.join(directory, name)

        if os.path.isfile(path):
            file_info[name] = {
                "path": path,
                "size": os.path.getsize(path)
            }

    return file_info


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--address", type=str, default="0.0.0.0")
    parser.add_argument("--port", type=int, default=3034)
    parser.add_argument("--mtu", type=int, default=1500)
    parser.add_argument("--dir", type=str, default="files")
    args = parser.parse_args()

    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.bind((args.address, args.port))

    file_list = get_file_list(args.dir)

    print(f"Listening on {sock}")
    print("Available files:")
    for name, info in file_list.items():
        print(f"- {name} ({info['size']} bytes)")

    while True:
        data, client = sock.recvfrom(2 ** 16)
        request = data.decode("utf-8").strip()

        cmd, _, filename = request.partition(" ")
        cmd = cmd.upper()
        filename = filename.strip()

        print(f"Received {request} from {client}")

        if filename not in file_list:
            sock.sendto(b"404 Not Found", client)
            print(f"Send 404 Not Found to {client}")
            continue

        if cmd == "INFO":
            size = str(file_list[filename]["size"])
            sock.sendto(size.encode("utf-8"), client)
            print(f"Send {size} to {client}")

        elif cmd == "DOWNLOAD":
            path = file_list[filename]["path"]

            with open(path, "rb") as f:
                while True:
                    chunk = f.read(args.mtu)
                    if not chunk:
                        break
                    sock.sendto(chunk, client)

            print(f"Send {filename} to {client}")

        else:
            sock.sendto(b"400 Bad Request", client)
            print(f"Send 400 Bad Request to {client}")


if __name__ == "__main__":
    main()
