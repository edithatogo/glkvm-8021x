FROM gcr.io/oss-fuzz-base/base-builder-rust@sha256:17f59091d55149f9559d853fcb2135315310a9069f1f2ca40516f4bc8c05eeb0
COPY . $SRC/glkvm-8021x
WORKDIR $SRC/glkvm-8021x
COPY .clusterfuzzlite/build.sh $SRC/
