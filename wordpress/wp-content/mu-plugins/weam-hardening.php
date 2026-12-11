<?php
/**
 * FILE: wordpress/wp-content/mu-plugins/weam-hardening.php
 * DOES: Must-use plugin that applies baseline WordPress hardening that cannot be switched off
 *       from wp-admin.
 * HOLDS: Disables XML-RPC and file editing, hides the WP version, and adds security headers.
 */
/**
 * Plugin Name: Weam Hardening (mu-plugin)
 */
defined('ABSPATH') || exit;

add_filter('xmlrpc_enabled', '__return_false');
remove_action('wp_head', 'wp_generator');
if (!defined('DISALLOW_FILE_EDIT')) { define('DISALLOW_FILE_EDIT', true); }

add_action('send_headers', function () {
    header('X-Content-Type-Options: nosniff');
    header('X-Frame-Options: SAMEORIGIN');
    header('Referrer-Policy: strict-origin-when-cross-origin');
    header('Permissions-Policy: camera=(), microphone=(), geolocation=()');
});
