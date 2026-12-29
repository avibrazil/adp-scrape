.PHONY: clean

IMAGE=ghcr.io/avibrazil/contrachequeadp

image:
	VER=`git log -1 --format=%cd-%h --date='format:%Y.%m.%d-%H.%M.%S'`; \
	podman build \
		-t ${IMAGE}:"$$VER" \
		-t ${IMAGE}:latest . && \
	podman push ${IMAGE}:"$$VER" && \
	podman push ${IMAGE}:latest

		

clean:
	rm -rf *.pdf *.pkl *.xlsx selenium-*.png *.log .ipynb_checkpoints __pycache__

