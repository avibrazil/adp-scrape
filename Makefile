.PHONY: clean

IMAGE=ghcr.io/avibrazil/contrachequeadp

image:
	podman build \
		-t ${IMAGE}:latest . && \
	podman push ${IMAGE}:latest

clean:
	rm -rf *.pdf *.pkl *.xlsx selenium-*.png *.log .ipynb_checkpoints __pycache__

