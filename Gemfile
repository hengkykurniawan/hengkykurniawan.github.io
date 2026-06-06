source "https://rubygems.org"

# Run locally with:  bundle install  &&  bundle exec jekyll serve
gem "jekyll", "~> 4.3"

# Plugins (also supported by the classic GitHub Pages build).
group :jekyll_plugins do
  gem "jekyll-sitemap"
  gem "jekyll-feed"
  gem "jekyll-seo-tag"
end

# Math equations are rendered with MathJax, loaded directly in
# _includes/custom-head.html — no math plugin needed.

# Windows / JRuby do not ship zoneinfo files; bundle tzinfo-data.
platforms :mingw, :x64_mingw, :mswin, :jruby do
  gem "tzinfo", ">= 1", "< 3"
  gem "tzinfo-data"
end

gem "http_parser.rb", "~> 0.6.0", :platforms => [:jruby]
