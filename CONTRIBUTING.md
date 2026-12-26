# How to contribute

Thanks for taking an interest in this collection. The goal is to keep it useful, careful, and easy to trust. Most contributions take only a few minutes.

## Pick a starting point

- Browse the [open issues](https://github.com/coreymcdaniel/philanthropy/issues), especially those labeled [good first issue](https://github.com/coreymcdaniel/philanthropy/issues?q=is%3Aissue+is%3Aopen+label%3A%22good+first+issue%22).
- If you want to work on an issue, leave a short comment saying so, so two people don't do the same thing.

## Suggest a resource

The easiest way is to [open an issue](https://github.com/coreymcdaniel/philanthropy/issues/new?template=suggest-a-resource.md) with the "Suggest a resource" template. A short note with the resource name, the URL, and why it belongs here is plenty.

If you would rather add it yourself, open a pull request:

1. Fork this repository and create a branch.
2. Add the resource to the right section of the [resource directory](directory/README.md), or to the Resources list in the [README](README.md), using the same format as the entries around it: a link, then a short, factual description.
3. Run the link check described below.
4. Open a pull request and say briefly why the resource belongs here.

## Add or improve a guide

Guides live in the [guides](guides/) folder. To add one:

1. Create a new Markdown file in `guides/` with a short, descriptive name, such as `guides/employer-matching-gifts.md`.
2. Follow the plain, practical tone of the existing guides. Say who the notes are for, link to primary sources, and add a short list of sources at the end.
3. Add the guide to the Contents list in the [README](README.md), and link it from any related guide where it would help a reader.
4. Run the link check, then open a pull request.

Small fixes, such as clearer wording or a missing cross-link, are welcome too.

## Fix a link

If a link no longer works or now points somewhere else:

1. Check whether the organization moved the page, and look for the new official address.
2. Update the link everywhere it appears. The link check lists every file and line where a link is used.
3. If there is no good replacement, remove the link or open an issue so it can be discussed.

## Check the links

From the repository root, run:

```
python3 scripts/check_links.py
```

It needs only Python 3 and lists each link as ok, a warning, or broken. Please fix any broken links before opening a pull request. A warning usually means a site refused an automated request, so open that link in a browser to confirm it still works, and mention it in the pull request.

## The website

The notes are also published as a website at [coreymcdaniel.github.io/philanthropy](https://coreymcdaniel.github.io/philanthropy/). The pages in `docs/` are generated from the Markdown files, so please edit the Markdown rather than the HTML. If you would like to refresh the site yourself, run `python3 scripts/build_site.py` and include the updated `docs/` files in your pull request. If you don't, that is fine; the site can be rebuilt when your change is merged.

## A few requests

- Please suggest resources that help people give thoughtfully or understand nonprofits better.
- Prefer primary sources and well-known public references.
- If you are sharing your own experience, please keep it factual and modest.
- Please do not submit invented or unverified claims about organizations or people.
