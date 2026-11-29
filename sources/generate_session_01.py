"""Importing this module has no file-write or PDF-build side effects."""
from guide_layout import render_session
session_01_html = render_session(1)
if __name__ == "__main__":
    from build_all_sessions import build_sessions
    build_sessions([1])
