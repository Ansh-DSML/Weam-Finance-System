# FILE: infra/wordpress/bootstrap.sh
# DOES: First-run WordPress provisioning script executed by the wpcli container.
# HOLDS: wp core install, theme and plugin activation, creation of the site pages with their
#       templates, front page and permalink settings.
set -e
cd /var/www/html
until wp db check >/dev/null 2>&1; do echo "waiting for database..."; sleep 3; done
if ! wp core is-installed 2>/dev/null; then
  wp core install --url="$WP_SITE_URL" --title="Weam" --admin_user="${WP_ADMIN_USER:-admin}" \
     --admin_password="${WP_ADMIN_PASSWORD:?set WP_ADMIN_PASSWORD}" --admin_email="${WP_ADMIN_EMAIL:-admin@weam.local}" --skip-email
fi
wp theme activate weam
wp plugin activate weam-core
wp rewrite structure '/%postname%/' --hard

mk() { # title slug template
  id=$(wp post list --post_type=page --name="$2" --field=ID | head -n1)
  [ -z "$id" ] && id=$(wp post create --post_type=page --post_status=publish --post_title="$1" --post_name="$2" --porcelain)
  [ -n "$3" ] && wp post meta update "$id" _wp_page_template "$3"
  echo "$id"
}
home=$(mk "Home" "home" "")
mk "Book a call" "book-a-call" "page-templates/template-book-call.php" >/dev/null
mk "Request a pilot" "request-a-pilot" "page-templates/template-pilot.php" >/dev/null
mk "Integrations" "integrations-page" "page-templates/template-integrations.php" >/dev/null
mk "Platform" "platform-page" "page-templates/template-product.php" >/dev/null
mk "Security and audit" "security" "" >/dev/null
mk "Privacy" "privacy" "" >/dev/null
wp option update show_on_front page
wp option update page_on_front "$home"
echo "WordPress ready: $WP_SITE_URL"
