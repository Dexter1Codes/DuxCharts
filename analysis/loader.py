import hashlib


def file_sha256(path):
    h = hashlib.sha256()

    with open(path, "rb") as f:
        chunk = f.read(8192)
        while chunk:
            h.update(chunk)
            chunk = f.read(8192)

    return h.hexdigest()


if __name__ == "__main__":
    path = "output/NIFTY.csv"
    print(file_sha256(path))
