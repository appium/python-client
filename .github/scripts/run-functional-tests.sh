#!/usr/bin/env bash
exec uv run pytest -v "$@" --doctest-modules --junitxml=junit/test-results.xml \
  --cov=appium --cov-report=xml --cov-report=html
