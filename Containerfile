# BUILD CONTAINER:
#
# podman build -t adpscrape .


# RUN CONTAINER:
# 
# IMAGE=ghcr.io/avibrazil/contrachequeadp
# # IMAGE=adpscrape
# podman run --rm \
#    --userns=keep-id \
#    --env-file "$HOME/Nextcloud.async/Documents/Olerites/Air Products/.env" \
#    -v "$HOME/Nextcloud.async/Documents/Olerites/Air Products/contas.AirProducts.yaml:/host/contas.yaml:ro" \
#    -v "$HOME/Nextcloud.async/Documents/Olerites/Air Products:/host/contracheque" \
#    $IMAGE
#
# RUN CONTAINER with WSLC on Windows
#
# cd contracheques
# wslc run --rm `
#    --env-file .env `
#    -v "./contas.AirProducts.yaml:/host/contas.yaml:ro" `
#    -v ".:/host/contracheque" `
#    ghcr.io/avibrazil/contrachequeadp

FROM fedora

# ENV ADP_USER
# ENV ADP_PASSWORD
# ENV ADP_SINCE
# ENV HEADLESS
# ENV PDF
# ENV PICKLE
# ENV DEBUG


RUN    dnf -y --setopt=tsflags=nodocs --setopt=install_weak_deps=False upgrade \
    && dnf -y --setopt=tsflags=nodocs --setopt=install_weak_deps=False install \
            selenium-manager \
            chromium \
            chromium-headless \
            chromedriver \
            xorg-x11-server-Xvfb \
            python-unversioned-command \
            python3-pyyaml \
            python3-pandas \
            python3-tabulate \
            python3-jinja2 \
            python3-beautifulsoup4 \
            python3-pyvirtualdisplay \
            python3-selenium \
            python3-openpyxl \
            python3-dotenv \
            python3-dotenv+cli \
            libglvnd-gles \
    && dnf clean all \
    && useradd -m extractor \
    && mkdir -p /host/contracheque \
    && chown -R extractor: /host

USER extractor
WORKDIR /home/extractor

ADD adpscrape.py .

ENTRYPOINT ["python", "adpscrape.py", "--headless=xvfb", "--contas=/host/contas.yaml", "--output=/host/contracheque"]

LABEL org.opencontainers.image.title          "Contracheque ADP"
LABEL org.opencontainers.image.description    "Extrai contracheques de ADP e faz relatórios e sumarizações"
LABEL org.opencontainers.image.vendor         "Avi Alkalay"
LABEL org.opencontainers.image.source         "https://github.com/avibrazil/adp-scrape"
LABEL org.opencontainers.image.licenses       "MIT"
LABEL org.opencontainers.image.version        "1.0.0"
