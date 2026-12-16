.PHONY: clean build
.DEFAULT_GOAL := build

VERSION := $(shell cat VERSION)

clean:
	rm -rf ./build

build:
	rm -rf ./build
	mkdir -p ./build
	cp -r ./src/* ./build/
	cd ./build && \
		sed -i "s/@@VERSION@@/$(VERSION)/g" manifest-termux.json && \
		sed -i "s/@@VERSION@@/$(VERSION)/g" net2gdl90.py && \
		termux-create-package manifest-termux.json
