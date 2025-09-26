# Antivirus ML Docker Container


## Build the Container

From the `docker` folder containing the `Dockerfile`:

```bash
cd fortnite-battlepass
docker build -t antivirus-ml .
```

## Run the Container

```bash
docker run -d -p 8080:8080 antivirus-ml
```

The container will start the Flask web service on port 8080.

## Usage

### Test with a PE file
```bash
curl -XPOST --data-binary @/path/to/file.exe http://127.0.0.1:8080/ -H "Content-Type: application/octet-stream"
```

Example response for a benign file:
```json
{"result": 0}
```

Example response for a malicious file:
```json
{"result": 1}
```