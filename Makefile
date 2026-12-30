.PHONY: clean

IMAGE=ghcr.io/avibrazil/contrachequeadp

image:
	VER=`git log -1 --format=%cd-%h --date='format:%Y.%m.%d-%H.%M.%S'`; \
	podman build \
		--annotation "org.opencontainers.image.title=Contracheque ADP" \
		--annotation "org.opencontainers.image.description=Extrai contracheques de ADP e faz relatórios e sumarizações" \
		--annotation "org.opencontainers.image.vendor=Avi Alkalay" \
		--annotation "org.opencontainers.image.source=https://github.com/avibrazil/adp-scrape" \
		--annotation "org.opencontainers.image.licenses=MIT" \
		--annotation "org.opencontainers.image.version=$$VER" \
		-t ${IMAGE}:"$$VER" \
		-t ${IMAGE}:latest . && \
	podman push ${IMAGE}:"$$VER" && \
	podman push ${IMAGE}:latest

		

clean:
	rm -rf *.pdf *.pkl *.xlsx selenium-*.png *.log .ipynb_checkpoints __pycache__

