#!/bin/sh
# Vercel build: copy the static site into dist/ (vercel.json caps buildCommand at 256 chars).
set -e
rm -rf dist
mkdir -p dist/projects dist/explore dist/about-me
cp index.html runner.png quad.glb avatar.glb quad_reconstruction_tutorial.mp4 dist/
cp projects/index.html dist/projects/
cp explore/index.html dist/explore/
cp -r about-me/index.html about-me/frames dist/about-me/
