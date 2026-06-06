---
layout: page
title: Blog
permalink: /blog
---

<p>Short notes on econometrics, economic theory, and teaching.</p>

{% if site.posts.size > 0 %}
<ul class="post-list" style="list-style: none; padding: 0;">
  {% for post in site.posts %}
  <li style="margin: 0 0 2em 0;">
    <span class="post-meta" style="font-size: 0.85em; opacity: 0.7;">{{ post.date | date: "%b %-d, %Y" }}</span>
    <h3 style="margin: 0.2em 0;">
      <a class="post-link" href="{{ post.url | relative_url }}">{{ post.title | escape }}</a>
    </h3>
    {% if post.excerpt %}
    <p>{{ post.excerpt | strip_html | truncatewords: 30 }}</p>
    {% endif %}
  </li>
  {% endfor %}
</ul>
{% else %}
<p>Belum ada tulisan.</p>
{% endif %}
