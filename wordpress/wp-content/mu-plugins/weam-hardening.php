<?php
/**
 * FILE: wordpress/wp-content/mu-plugins/weam-hardening.php
 * DOES: Must-use plugin that applies baseline WordPress hardening that cannot be switched off
 *       from wp-admin.
 * HOLDS: Disables XML-RPC, file editing and application passwords, forces HTTPS for sign-in and admin on a production site, hides the WP version, keeps the list of user names private (REST users route, ?author=N,
 *       author sitemap), gives the same message for a wrong user and a wrong password, takes minor core security updates automatically while leaving plugin and theme
 *       updates to the weekly review, and adds the frame header for WordPress's own pages (the gateway owns the other security headers).
 */
/**
 * Plugin Name: Weam Hardening (mu-plugin)
 */
defined('ABSPATH') || exit;

add_filter('xmlrpc_enabled', '__return_false');
add_filter('wp_is_application_passwords_available', '__return_false');   // API passwords would bypass any two-factor step on the real login
remove_action('wp_head', 'wp_generator');
add_filter('the_generator', '__return_empty_string');
if (!defined('DISALLOW_FILE_EDIT')) { define('DISALLOW_FILE_EDIT', true); }
// On a live site (WP_ENVIRONMENT_TYPE=production) sign-in and admin only ever travel over HTTPS, and the cookies are marked secure. Local and staging over plain HTTP are left alone.
if (!defined('FORCE_SSL_ADMIN') && function_exists('wp_get_environment_type') && wp_get_environment_type() === 'production') { define('FORCE_SSL_ADMIN', true); }

// Minor core releases are security fixes: take them without waiting for a person. Major releases, plugins and themes are reviewed first (docs/SECURITY.md, weekly review).
add_filter('allow_minor_auto_core_updates', '__return_true');
add_filter('allow_major_auto_core_updates', '__return_false');
add_filter('auto_update_plugin', '__return_false');
add_filter('auto_update_theme', '__return_false');

// A visitor must not be able to list the names that can sign in.
add_filter('rest_endpoints', static function (array $endpoints): array {
    if (!is_user_logged_in()) {
        foreach (array_keys($endpoints) as $route) {
            if (preg_match('#^/wp/v2/users#', $route)) { unset($endpoints[$route]); }
        }
    }
    return $endpoints;
});
add_filter('wp_sitemaps_add_provider', static fn($provider, $name) => $name === 'users' ? false : $provider, 10, 2);
add_action('template_redirect', static function (): void {
    if (!is_user_logged_in() && (isset($_GET['author']) || is_author())) {     // /?author=1 redirects to /author/<login>/, which names the account
        status_header(404);
        nocache_headers();
        include get_404_template();
        exit;
    }
}, 0);

// "Unknown username" and "wrong password" read differently by default, which tells a guesser which names exist.
add_filter('login_errors', static fn() => 'Those details did not match. Check them and try again.');

add_action('send_headers', function () {
    header('X-Frame-Options: SAMEORIGIN');       // the public pages are stricter (frame-ancestors in the Content-Security-Policy); WordPress admin needs same-origin frames
});
