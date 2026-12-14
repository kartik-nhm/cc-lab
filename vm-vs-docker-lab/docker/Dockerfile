FROM ubuntu:22.04

ENV DEBIAN_FRONTEND=noninteractive

RUN apt-get update && apt-get install -y --no-install-recommends \
    sysbench \
    fio \
    iperf3 \
    apache2-utils \
    wrk \
    curl \
    procps \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /benchmarks
CMD ["/bin/bash"]
