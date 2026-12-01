---
layout: page
title: Publications
permalink: /publications/
---

{%- comment -%}
  The list is generated from UGent Biblio by scripts/fetch_biblio_publications.py
  (_data/publications.yml, newest first). Entries whose Biblio ID appears in
  _data/publications_exclude.yml are not shown.

  Teaser figure: assets/img/teasers/<Biblio ID>.webp (or .png/.jpg), 3:2, e.g. 504x336 px.
  Any of the entry's Biblio IDs works. Without one, teasers/placeholder.webp is shown.
{%- endcomment -%}

{% assign excluded = site.data.publications_exclude %}
{% assign teaser_exts = "webp,png,jpg,jpeg" | split: "," %}
{% assign shown = 0 %}
{% for pub in site.data.publications %}
  {% assign hide = false %}
  {% for ex in excluded %}
    {% assign ex_id = ex.id | default: ex | append: "" | strip %}
    {% if ex_id != "" %}
      {% for vid in pub.ids %}
        {% if ex_id contains vid %}{% assign hide = true %}{% endif %}
      {% endfor %}
    {% endif %}
  {% endfor %}
  {% unless hide %}
  {% assign shown = shown | plus: 1 %}
  {% assign teaser = "" %}
  {% for vid in pub.ids %}
    {% for ext in teaser_exts %}
      {% if teaser == "" %}
        {% assign teaser_path = "/assets/img/teasers/" | append: vid | append: "." | append: ext %}
        {% assign teaser_file = site.static_files | where: "path", teaser_path | first %}
        {% if teaser_file %}{% assign teaser = teaser_path %}{% endif %}
      {% endif %}
    {% endfor %}
  {% endfor %}
  <article class="pub-item">
    <div class="pub-text">
      <h3>
        {% if pub.url %}
        <a href="{{ pub.url }}" target="_blank" rel="noopener">{{ pub.title | escape }}</a>
        {% else %}
        {{ pub.title | escape }}
        {% endif %}
      </h3>
      <p>
        <strong>{{ pub.authors | escape }}</strong><br/>
        {{ pub.venue | escape }}{% if pub.venue != "" and pub.year %}, {% endif %}{{ pub.year }}
      </p>
    </div>
    {% if pub.url %}<a class="pub-teaser" href="{{ pub.url }}" target="_blank" rel="noopener" tabindex="-1" aria-hidden="true">{% else %}<span class="pub-teaser" aria-hidden="true">{% endif %}
      <img src="{{ teaser | default: '/assets/img/teasers/placeholder.webp' | relative_url }}" alt="" width="168" height="112" loading="lazy">
    {% if pub.url %}</a>{% else %}</span>{% endif %}
  </article>
  {% endunless %}
{% endfor %}

{% if shown == 0 %}
  <div class="empty-state">
    <h3>No publications listed yet</h3>
  </div>
{% endif %}
