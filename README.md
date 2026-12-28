# Ahmad Ashraf Galal

Edit [data.json](data.json) for portfolio content. The HTML is generated. Do not edit the preview files.

- `profile` controls the hero, tagline, time zone and CV filename. `about` holds one paragraph per entry.
- `experience` lists jobs in display order. Copy an object to add a job. Change company, website, logo, role, start, end, responsibilities and technologies. Use Present for the current employer in structured data. Put new logo files under images/ and use a path like images/company.svg. Logo and website can be omitted.
- `stack` groups technologies. New names work without icons. Known icons live in templates/icons.json.
- `projects` uses a unique `id`, `name`, `period`, `summary`, visible `highlights`, `technologies` and a character `message` for each entry. Set `logo` to a square image path under `images/` for a project logo.
- `education` lists qualifications, university first. Use **bold** inside paragraphs for emphasis.
- `contact` contains social links and email. `messages` sets the character's section greetings. Later jobs and projects use their own message.
- `seo` sets the homepage title, description and topics. Review these and the About text after changing jobs.

Keep double quotes and commas between entries. Everything committed to a public repo is public, including the CV and WhatsApp link.

## Preview and publish

Run `python3 build.py` (Python 3.9+, standard library only), then open `_site/index.html`.
For a fresh HTTP preview run `python3 -m http.server 8000 --directory _site`.

In GitHub Settings → Pages select GitHub Actions and set the custom domain to ahmadashraf.site.
Push to main or edit data.json on GitHub and commit to main. The Publish portfolio workflow builds the homepage and deploys only _site. Check Actions for errors or manually run the workflow after initial setup.
