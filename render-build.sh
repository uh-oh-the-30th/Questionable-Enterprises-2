#!/usr/bin/env bash
set -o errexit

STORAGE_DIR=/opt/render/project/.render

if [ ! -d "$STORAGE_DIR/chrome" ]; then
  echo "...Installing Google Chrome..."
  mkdir -p $STORAGE_DIR/chrome
  cd $STORAGE_DIR/chrome
  wget -q https://googleapis.com
  unzip -q chrome-linux64.zip
  rm chrome-linux64.zip
else
  echo "...Chrome already installed..."
fi

if [ ! -d "$STORAGE_DIR/chromedriver" ]; then
  echo "...Installing ChromeDriver..."
  mkdir -p $STORAGE_DIR/chromedriver
  cd $STORAGE_DIR/chromedriver
  wget -q https://googleapis.com
  unzip -q chromedriver-linux64.zip
  rm chromedriver-linux64.zip
else
  echo "...ChromeDriver already installed..."
fi

pip install -r requirements.txt
