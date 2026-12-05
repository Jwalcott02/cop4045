"""Flask comment board web application.

COP 4045, Homework 4, Problem 5.
Author: Justice Walcott

At URL "/" the user is greeted by the name stored in the Flask session and
can post a comment with hashtags. Every comment is saved, with its author,
date/time, hashtags and text, to the CSV file ``comments.csv``. All saved
comments are shown in a "Recent Posts" table, newest first. A search form
opens URL "/search", which lists the comments containing all the search
words or hashtags (ignoring case), optionally limited to one author.

Usage:
    py app.py
Then open http://127.0.0.1:5000/ in a web browser.
"""

import csv
import os
import secrets
from datetime import datetime

from flask import Flask, redirect, render_template, request, session, url_for

PROGRAM_AUTHOR = 'Justice Walcott'
DEFAULT_NAME = 'Guest'
DATE_FORMAT = '%Y-%m-%d %H:%M:%S'
CSV_FIELDS = ['author', 'datetime', 'hashtags', 'text']
CSV_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                        'comments.csv')

app = Flask(__name__)
app.secret_key = os.environ.get('FLASK_SECRET_KEY', secrets.token_hex(16))


TAG_COLOR_COUNT = 6  # Number of .tag-N color classes in static/style.css.


@app.template_filter('tag_color')
def tag_color(tag):
    """Picks a color class number for a hashtag.

    The number depends only on the tag's letters (ignoring case), so the
    same hashtag always gets the same color on every page.

    Args:
        tag: A hashtag such as ``"#Heat"``.

    Returns:
        An int from 0 to TAG_COLOR_COUNT - 1, used as the CSS class
        ``tag-<number>``.
    """
    return sum(ord(ch) for ch in tag.lower()) % TAG_COLOR_COUNT


def normalize_hashtags(raw):
    """Cleans a comma-separated hashtag string.

    Each tag is stripped of spaces and given a leading '#' if it is missing.
    Empty tags are dropped.

    Args:
        raw: The hashtag text typed by the user, e.g. ``"#NBA, Heat"``.

    Returns:
        A comma-separated string of hashtags, e.g. ``"#NBA,#Heat"``.
    """
    tags = []
    for tag in raw.split(','):
        tag = tag.strip().replace(' ', '')
        if not tag or tag == '#':
            continue
        if not tag.startswith('#'):
            tag = '#' + tag
        tags.append(tag)
    return ','.join(tags)


def load_comments(path=CSV_PATH):
    """Reads all saved comments from the CSV file.

    Args:
        path: Path of the CSV file holding the comments.

    Returns:
        A list of dicts with keys 'author', 'datetime', 'hashtags' and
        'text', ordered newest first. The list is empty if the file does
        not exist yet.
    """
    if not os.path.exists(path):
        return []
    with open(path, newline='', encoding='utf-8') as csv_file:
        comments = list(csv.DictReader(csv_file))
    # Comments are appended in time order, so reversing puts newest first.
    comments.reverse()
    return comments


def save_comment(author, hashtags, text, path=CSV_PATH):
    """Appends one comment to the CSV file, writing a header if needed.

    Args:
        author: Name of the user who wrote the comment.
        hashtags: Comma-separated hashtags, e.g. ``"#NBA,#Heat"``.
        text: The comment text.
        path: Path of the CSV file holding the comments.

    Returns:
        The dict that was written to the file.
    """
    comment = {
        'author': author,
        'datetime': datetime.now().strftime(DATE_FORMAT),
        'hashtags': hashtags,
        'text': text,
    }
    write_header = not os.path.exists(path) or os.path.getsize(path) == 0
    with open(path, 'a', newline='', encoding='utf-8') as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=CSV_FIELDS)
        if write_header:
            writer.writeheader()
        writer.writerow(comment)
    return comment


def split_search_terms(search_text):
    """Splits search text into lowercase words and hashtags.

    Spaces and commas both separate terms, so ``"Heat win"`` and
    ``"#NBA,#Heat"`` each give two terms.

    Args:
        search_text: The text typed into the search form.

    Returns:
        A list of non-empty lowercase search terms.
    """
    return search_text.replace(',', ' ').lower().split()


def comment_matches(comment, terms, author=''):
    """Checks whether a comment matches a search.

    A comment matches when every term appears, ignoring case, in its text
    or hashtags, and, if an author is given, when the comment's author is
    that name, ignoring case.

    Args:
        comment: A comment dict as returned by load_comments().
        terms: Lowercase search terms from split_search_terms().
        author: Author name to match, or an empty string for any author.

    Returns:
        True if the comment matches the search, otherwise False.
    """
    author = author.strip().lower()
    if author and comment['author'].strip().lower() != author:
        return False
    searchable = (comment['text'] + ' ' + comment['hashtags']).lower()
    return all(term in searchable for term in terms)


@app.route('/', methods=['GET', 'POST'])
def index():
    """Shows the comment form and recent posts, and handles new comments.

    On POST, the user name is saved in the session and, if a comment was
    entered, the comment is stored in the CSV file. The browser is then
    redirected back to "/" so that reloading the page does not post the
    comment a second time.

    Returns:
        The rendered page for GET, or a redirect response for POST.
    """
    if request.method == 'POST':
        name = request.form.get('username', '').strip()
        if name:
            session['name'] = name
        text = request.form.get('comment', '').strip()
        if text:
            save_comment(session.get('name', DEFAULT_NAME),
                         normalize_hashtags(request.form.get('hashtags', '')),
                         text)
        return redirect(url_for('index'))

    return render_template('index.html',
                           name=session.get('name', DEFAULT_NAME),
                           comments=load_comments(),
                           program_author=PROGRAM_AUTHOR)


@app.route('/search')
def search():
    """Shows the saved comments that match the search form.

    The search text and author come from the 'text' and 'author' URL
    query parameters. Matching comments are shown newest first.

    Returns:
        The rendered search results page.
    """
    search_text = request.args.get('text', '').strip()
    author = request.args.get('author', '').strip()
    terms = split_search_terms(search_text)
    results = [comment for comment in load_comments()
               if comment_matches(comment, terms, author)]
    return render_template('search.html',
                           search_text=search_text,
                           author=author,
                           comments=results,
                           program_author=PROGRAM_AUTHOR)


if __name__ == '__main__':
    app.run(debug=True)
