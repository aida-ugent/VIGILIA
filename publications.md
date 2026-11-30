---
layout: page
title: Publications
permalink: /publications/
---

{%- comment -%}
  The list is generated from UGent Biblio by scripts/fetch_biblio_publications.py
  (_data/publications.yml, newest first). Entries whose Biblio ID appears in
  _data/publications_exclude.yml are not shown.
{%- endcomment -%}

{% assign excluded = site.data.publications_exclude %}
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
  <article class="pub-item">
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
  </article>
  {% endunless %}
{% endfor %}

{% if shown == 0 %}
  <div class="empty-state">
    <h3>No publications listed yet</h3>
  </div>
{% endif %}
