FROM docker.1ms.run/python:3.6-alpine

ENV PIP_INDEX_URL=https://pypi.tuna.tsinghua.edu.cn/simple/
ENV PIP_TRUSTED_HOST=pypi.tuna.tsinghua.edu.cn

WORKDIR /pb
ADD . /build

RUN echo 'https://mirrors.aliyun.com/alpine/v3.12/main' > /etc/apk/repositories \
    && apk add --no-cache --virtual .build-deps git \
    && pip install --no-cache-dir /build \
    && apk del .build-deps

CMD ["python", "-m", "pb"]