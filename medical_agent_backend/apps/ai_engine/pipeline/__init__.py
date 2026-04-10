"""Refactored AI pipeline package.

This package avoids eager imports so Django management commands can load the
application without importing heavy ML dependencies.
"""
