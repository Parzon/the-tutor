def store(chunks, path):
    sizes = []

    def parts():
        for chunk in chunks:
            sizes.append(len(chunk))
            yield chunk.decode()

    save(path, parts())
    return sum(sizes)
