# sphinx-persistence

This extension saves your readers' work in a Jupyter Book, TeachBooks or Sphinx website.

Without it, everything a reader does in an interactive book is lost when they refresh or close the page. This includes quiz answers, code they edited and exercises they filled in. With this extension, all of it comes back when the reader returns, even days later. The extension stores everything in the reader's own browser. There is no server and no account, and no data leaves the reader's computer.

You can try every feature in the [example book](https://omarkammouh.github.io/sphinx-persistence-example/main/). Its source is in the [sphinx-persistence-example](https://github.com/omarkammouh/sphinx-persistence-example) repository.

## Installation

You need to add two lines and then rebuild your book.

1. Add this line to your book's `requirements.txt`:

   ```
   sphinx-persistence @ git+https://github.com/TeachBooks/sphinx-persistence
   ```

2. Add the extension to your book's `_config.yml`:

   ```yaml
   sphinx:
     extra_extensions:
       - sphinx_persistence
   ```

For a plain Sphinx project without Jupyter Book, add `"sphinx_persistence"` to the `extensions` list in `conf.py` instead.

The extension is not on PyPI yet. The line above installs the latest version from GitHub each time your book is built. To keep one version, add a commit id to the end of the line, for example `@41ad615` (version 0.5.2).

With no further settings, the extension saves the reader's work and adds a menu with Export, Import and Reset to the page header. It adds nothing else to your pages. You can turn on the progress controls (checkboxes, circles in the sidebar, and Reset buttons per activity) one by one, as [Settings](#settings) explains.

## Saving the reader's work

The extension saves the four kinds of work below, and saving is on by default.

### Form fields

The extension saves anything a reader types or selects in text boxes, text areas, checkboxes, radio buttons, dropdowns and sliders. It saves in the background a moment after each change, and once more when the reader leaves the page. So nothing is lost when a reader closes the tab in the middle of a sentence. When the reader comes back, every field is filled in as they left it. The extension also picks up fields that a script adds after the page has loaded.

This part is always on, because the other parts build on it. To keep one field out of saving, such as a search box, put `data-persistence="off"` on the field or on an element around it:

```html
<div data-persistence="off">
  <input type="text" placeholder="This field is not saved">
</div>
```

### Live code cells

If your book has executable code cells (thebe, or "Live Code"), the extension saves the code a reader writes or changes in a cell. The next time the reader opens the page, the code is back in the cell. The extension saves only the code and not the output, so the reader runs the cell again to see the output.

Each saved edit also remembers what the original cell looked like. If you later change that cell in a new version of your book, the old edit no longer matches, and the extension skips it. This way a reader never sees their code appear in a cell where it does not belong.

The extension also stops thebe's "unsaved work" pop-up when a reader leaves the page, because the work is already saved.

Turn it off with `persistence_code_cells: false`.

### Quiz answers

The extension saves answers to TeachBooks-Questions quizzes. It saves which option the reader picked in a multiple-choice question and what they typed into a math answer field. When the reader reloads the page, the answer is selected again. If the reader had pressed Check, the feedback (correct or incorrect) comes back as well.

Turn it off with `persistence_questions: false`.

### Custom HTML activities

Many books contain small exercises written directly in HTML, such as sorting, matching and click-to-classify exercises. Normally another script cannot save these, because each activity keeps its state in its own code. This extension records the clicks a reader makes inside such an activity. When the reader reloads the page, the extension replays those clicks, and the activity rebuilds itself step by step. If the reader had pressed Check, the graded result comes back as well. You do not need to change the activities themselves.

An activity must sit inside an HTML element with an id, for example `<div id="sorting-exercise">`. The extension uses that id to know which activity a click belongs to. Clicks in an activity without such an id are not saved. Give every activity its own id, and keep the id the same in later versions of your book. If the id changes, readers lose their saved work in that activity.

Turn it off with `persistence_activities: false`. To skip single activities, such as timed games, list their ids in `persistence_activity_exclude_ids`. To skip part of a page, such as a deck of flip cards that should always open face up, put `data-persistence="off"` on an element around it. Both settings also stop clicks that an older version of the book saved from being replayed.

## Export, Import and Reset

The extension adds a disk icon to the page header, and it is on by default. The icon opens a menu with three actions: Export (a file with an arrow out), Import (a file with an arrow in) and Reset (a bin). Each action has its name in the menu, so readers can see what it does, and the header stays short.

![The menu with Export, Import and Reset](docs/toolbar-menu.png)

Saved work lives in one browser on one computer. Export and Import move it between computers. Export downloads one file with all saved work in the whole book, and Import loads such a file back in. A student can work in the university library, export the file and continue at home. The file also works as a backup in case the browser clears its storage.

The export file is a JSON file. It holds a format version (`schemaVersion`, now 2), the book id, the book title, the export date and the saved items. The book title comes from Sphinx's `html_title`. The book id is the storage identifier: `persistence_book_id` when set, otherwise the detected book root path, such as `/` for a book on `https://domain.com/`, `/book1/` for a book on `https://domain.com/book1/` or `/book2/book1/` for a book on `https://domain.com/book2/book1/`.

Import checks the file first. If the file comes from a different book, the reader sees a warning before anything changes. Code edits that no longer match the current version of the book are skipped.

Reset lets a reader start over. It asks whether to clear only the current page ("Current Page Only") or the whole book ("Entire Book"). Then it deletes the saved work and reloads the page in its original state.

Turn the menu off with `persistence_toolbar: false`.

## Progress controls

The extension can also add controls that help readers track how far they are. These controls are off by default, so readers of an existing book see no new buttons after you install the extension. Each control has its own setting, so you can turn on only the ones you want.

### Checkbox at the end of each page

With `persistence_page_checkbox: true`, every page ends with a "Mark this section as complete" checkbox. The reader ticks it when they are done with the page.

![Mark this section as complete checkbox](docs/mark-complete.png)

### Circles in the sidebar

With `persistence_sidebar_ticks: true`, every page in the left sidebar gets a small circle at the right edge. The reader clicks the circle to mark that page as done, and the circle turns into a filled tick. Clicking it again undoes it, and the reader stays on the page they are reading. The reader can then see at a glance which pages they have finished. This works without the checkbox at the end of the page. When both are on, they stay in step, because they save the same value.

![Circles in the sidebar, two pages marked as done](docs/sidebar-circles.png)

To leave out pages such as the credits, list them in `persistence_sidebar_exclude`. They do not get a circle or a checkbox at the end of the page. Write the names as in `_toc.yml`, without extension. Wildcards work as in Sphinx's `exclude_patterns`:

```yaml
persistence_sidebar_exclude:
  - credits
  - appendix/*
```

### "Mark as done" after each activity

With `persistence_activity_checkboxes: true`, every learning activity ends with a "Mark as done" checkbox. The extension finds learning activities in two ways. The first is an HTML element with `data-learning-activity="true"` that contains an element with the class `la-title`. The text of that `la-title` element must start with "Learning activity:", otherwise the activity does not get a checkbox or a Reset button. The second is a heading that starts with "Learning activity:".

### Reset button after each activity

With `persistence_activity_reset: true`, every learning activity that is written in HTML ends with a "Reset" button. This button clears the saved answers of that one activity and starts the activity again without reloading the page. It keeps the "Mark as done" tick. An activity with a canvas, a timer or page-wide listeners cannot be restarted this way, so the page reloads instead. If such an activity has its own reset control, name it in `data-persistence-reset`, for example `<div id="my-activity" data-learning-activity="true" data-persistence-reset="#my-reset">`. The button then presses that control and the page does not reload. Activities written as Markdown headings do not get this button, because they have no saved state of their own.

### Checkboxes in the text

You can also put a checkbox anywhere in your text. Type it in a Markdown page or in a Markdown cell of a notebook:

```md
Install Mesa {checkmark}`Installed` before you continue.

{checkmark}`Mark part 1 as done <part-1>`
```

The first one sits inside the sentence. The second one stands alone, for example at the end of a part of a long page. The label is up to you, so readers can see what the checkbox belongs to. You do not have to turn on a setting for this.

The name between `<` and `>` is optional. The extension saves the tick under this name, or under the label when you leave the name out. Add a name if you may change the label later, because a new name means that readers lose their tick. Every checkbox on a page needs its own name. If two are the same, Sphinx gives a warning when you build the book. In a plain Sphinx project with reStructuredText pages, type `` :checkmark:`Installed` ``.

A checkbox cannot be part of a heading. It is left out of a PDF and of other output that is not a website.

## Limitations

### What is saved and what is not

Each item below was tested in a TeachBooks book: the item was filled in or clicked, and then the page was opened again in a new visit (version 0.5.0, Chrome, November 2026).

| Saved and restored | Not saved |
|---|---|
| Text boxes and text areas | Text typed into an element that is not a form field (`contenteditable`) |
| Checkboxes and radio buttons | Anything inside an iframe, such as YouTube, H5P or Grasple |
| Dropdown lists, also with several choices | Drag-and-drop moves in an HTML activity |
| Sliders, number, date and colour fields | Canvas animations and games, on purpose: they start again |
| Code edited in live code cells | The output of code cells: run the cell again to see it |
| TeachBooks-Questions answers: single choice, several choices, text and math answers | Which tab of a tab set is open, and whether a dropdown (`{dropdown}`) is open |
| HTML activities that the reader works with by clicking, also when the activity shuffles its items on each load | |
| "Mark as done" checkboxes, checkboxes in the text, the page checkbox and the sidebar circles | |

An HTML activity is saved through the reader's clicks, so an activity that the reader works with by dragging or typing into elements that are not form fields loses that work. Form fields inside an activity are saved like any other form field. Interactive widgets in live code (ipywidgets) were not tested.

### Several books on one web address

A browser shares storage between books on the same origin. The extension normally identifies each book from its deployed `_static` directory, so books at `https://domain.com/`, `https://domain.com/book1/` and `https://domain.com/book2/book1/` have separate saved work. Export, Import and Reset use the current book's saved work. Reset also clears H5P data without book scoping.

To choose the storage identifier yourself, set a unique `persistence_book_id` for each book:

```yaml
sphinx:
  config:
    persistence_book_id: "book1-2026"
```

An explicit ID is needed when the scripts are served from a different origin, and is recommended when books share a `_static` directory. All books on the same origin still share the browser's storage limit, typically about 5 MB.

Keep the ID or deployed book root stable: changing it starts a separate storage space, and existing saved work and exports are not migrated. Code edits saved by older versions are not restored automatically.

### Changes to your book

- A saved code edit belongs to the cell's position on the page. If you add or remove a code cell above it, the extension skips the old edit, so the reader does not see it in the wrong cell, but the edit is lost.
- A saved quiz answer, activity or checkbox belongs to the page path and its own id or title. If you rename a page, an activity id or an activity title, readers lose what they saved there.

### Theme

The extension is built for books that use the TeachBooks or sphinx-book-theme page layout. The menu with Export, Import and Reset goes into that theme's page header. With another theme, the progress icon floats in the bottom-right corner of the page, and only the checkboxes in the text appear, not the other progress controls.

## Settings

All settings are optional. In a Jupyter Book or TeachBooks book, put them in `_config.yml` under `sphinx:` and then `config:`, next to your other Sphinx settings. In a plain Sphinx project, put them in `conf.py`. Rebuild the book after you change a setting.

This example turns on all progress controls:

```yaml
sphinx:
  extra_extensions:
    - sphinx_persistence
  config:
    persistence_page_checkbox: true
    persistence_sidebar_ticks: true
    persistence_activity_checkboxes: true
    persistence_activity_reset: true
```

The table lists every setting in the order of this README.

| Setting | Default | What it does |
|---|---|---|
| `persistence_code_cells` | `true` | Saves the code readers write in live code cells. |
| `persistence_questions` | `true` | Saves TeachBooks-Questions answers. |
| `persistence_activities` | `true` | Saves custom HTML activities. |
| `persistence_activity_exclude_ids` | `[]` | Lists the ids of HTML activities that should never be saved, such as timed games. |
| `persistence_toolbar` | `true` | Shows a menu with Export, Import and Reset behind a progress icon in the page header. |
| `persistence_page_checkbox` | `false` | Adds a "Mark this section as complete" checkbox at the end of every page. |
| `persistence_sidebar_ticks` | `false` | Adds a circle next to every page in the sidebar. The reader clicks it to mark the page as done, and it shows a tick when the page is done. |
| `persistence_sidebar_exclude` | `[]` | Lists the pages that do not get a circle in the sidebar or a checkbox at the end of the page. |
| `persistence_activity_checkboxes` | `false` | Adds a "Mark as done" checkbox after every learning activity. |
| `persistence_activity_reset` | `false` | Adds a "Reset" button after every learning activity written in HTML. |
| `persistence_book_id` | `""` | Overrides the automatically detected storage scope and identifies exports. Use a unique ID for each book. |

## Good to know

- The extension saves work per browser and per computer. To move it to another computer, use Export on the first computer and Import on the second.
- Browsers give a website about 5 MB of storage. If a reader fills it, they get a warning, so no work is lost without notice.

## Contribute

Found a problem or have an idea? Open an [issue](https://github.com/TeachBooks/sphinx-persistence/issues), or fork the repository and open a pull request. Please describe what you did, what you expected and what happened, and name your browser.

The JavaScript files are in `src/sphinx_persistence/static/`. Sphinx serves the installed copy of the package. So after you edit a file, reinstall the package from your checkout before you rebuild the book you test with:

```
pip install --force-reinstall --no-deps /path/to/sphinx-persistence
```

The [example book](https://github.com/omarkammouh/sphinx-persistence-example) is a good place to test a change, because it uses every feature on a small number of pages.

## Licence

The extension is licensed under the [MIT licence](LICENSE).
