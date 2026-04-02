FROM docker.1ms.run/python:3.13-alpine

ENV PIP_INDEX_URL=https://pypi.tuna.tsinghua.edu.cn/simple/
ENV PIP_TRUSTED_HOST=pypi.tuna.tsinghua.edu.cn
ENV UV_INDEX_URL=https://pypi.tuna.tsinghua.edu.cn/simple/

WORKDIR /pb
ADD . /build

RUN echo 'https://mirrors.aliyun.com/alpine/v3.13/main' > /etc/apk/repositories \
    && apk add --no-cache --virtual .build-deps git \
    && pip install uv \
    && uv pip install --system /build \
    && apk del .build-deps

CMD ["python", "-m", "pb"]
