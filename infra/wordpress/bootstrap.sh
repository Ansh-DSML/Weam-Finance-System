# FILE: infra/wordpress/bootstrap.sh
# DOES: First-run WordPress provisioning script executed by the wpcli container.
# HOLDS: wp core install, theme and plugin activation, creation of the site pages with their
#       templates (the style guide as a draft), the seeded command cards and FAQ posts, front page and permalink settings.
set -e
cd "${WP_PATH:-/var/www/html}"          # Docker default; scripts/local_stack.py sets WP_PATH for the no-Docker stack
# wait until WordPress can reach its database (works for MySQL and for the SQLite drop-in, unlike `wp db check`)
until wp eval 'exit(0);' --skip-plugins --skip-themes >/dev/null 2>&1; do echo "waiting for database..."; sleep 3; done
if ! wp core is-installed 2>/dev/null; then
  wp core install --url="$WP_SITE_URL" --title="weam|FinanceOS" --admin_user="${WP_ADMIN_USER:-admin}" \
     --admin_password="${WP_ADMIN_PASSWORD:?set WP_ADMIN_PASSWORD}" --admin_email="${WP_ADMIN_EMAIL:-admin@weam.local}" --skip-email
fi
wp theme activate weam
wp option update blogname "weam|FinanceOS" >/dev/null          # the brand name: page titles end with it, so an older install is renamed too
wp option update blogdescription "A finance service for franchise and multi-location brands" >/dev/null
wp plugin activate weam-core
# WordPress ships two plugins the site never uses (an anti-spam service and a sample). An inactive plugin is still code on the server: remove them (a no-op once gone).
wp plugin delete akismet hello 2>/dev/null || true
wp rewrite structure '/%postname%/' --hard

mk() { # title slug template [status]   (status defaults to publish). The lookup names every status: "any" skips drafts, so a draft page was created again on every run.
  id=$(wp post list --post_type=page --post_status=publish,draft,pending,private,future --name="$2" --field=ID | head -n1)
  [ -z "$id" ] && id=$(wp post create --post_type=page --post_status="${4:-publish}" --post_title="$1" --post_name="$2" --porcelain)
  [ -n "$3" ] && wp post meta update "$id" _wp_page_template "$3" >/dev/null
  echo "$id"
}
mkc() { # title slug template parent_id   (a child page, e.g. /solutions/up-to-100-locations/)
  id=$(mk "$1" "$2" "$3")
  wp post update "$id" --post_parent="$4" --post_title="$1" >/dev/null
  echo "$id"
}
# pages created by older runs lived at /integrations-page/ and /platform-page/; the nav, sitemap and CPT URLs use the clean slugs
for pair in integrations-page:integrations platform-page:platform; do
  old=${pair%%:*}; new=${pair##*:}
  oid=$(wp post list --post_type=page --post_status=publish,draft,pending,private,future --name="$old" --field=ID | head -n1)
  [ -n "$oid" ] && wp post update "$oid" --post_name="$new" >/dev/null
done
home=$(mk "Home" "home" "")
mk "Book a call" "book-a-call" "page-templates/template-book-call.php" >/dev/null
mk "Request a pilot" "request-a-pilot" "page-templates/template-pilot.php" >/dev/null
mk "Integrations" "integrations" "page-templates/template-integrations.php" >/dev/null
plat=$(mk "Services" "platform" "page-templates/template-platform.php"); wp post update "$plat" --post_title="Services" >/dev/null     # the URL stays /platform/; only the name changed
sol=$(mk "Plans by size" "solutions" "page-templates/template-solutions.php"); wp post update "$sol" --post_title="Plans by size" >/dev/null
mkc "Up to 100 locations" "up-to-100-locations" "page-templates/template-audience.php" "$sol" >/dev/null
mkc "Over 100 locations" "over-100-locations" "page-templates/template-audience.php" "$sol" >/dev/null
mk "Security and audit" "security" "" >/dev/null
mk "Privacy" "privacy" "" >/dev/null
mk "Terms of use" "terms" "" >/dev/null
mk "About and contact" "about" "" >/dev/null   # /case-studies/ is the post type archive, not a page
mk "Style guide" "style-guide" "page-templates/template-style-guide.php" draft >/dev/null   # internal review page: a draft, so visitors get a 404
# WordPress ships a sample page and a "Hello world" post: public, indexable, off-brand. Remove them once (a no-op on re-runs).
for slug in sample-page; do sid=$(wp post list --post_type=page --name="$slug" --field=ID | head -n1); [ -n "$sid" ] && wp post delete "$sid" --force; done
for pid in $(wp post list --post_type=post --name=hello-world --field=ID); do wp post delete "$pid" --force; done
# cards and FAQ become editable posts (only missing ones are created, editors' changes are never overwritten)
wp eval 'echo "seeded: " . weam_seed_content() . "\n";'
wp rewrite flush --hard >/dev/null
wp option update show_on_front page
wp option update page_on_front "$home"
echo "WordPress ready: $WP_SITE_URL"
