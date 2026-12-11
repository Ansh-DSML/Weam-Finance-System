<?php
/**
 * FILE: wordpress/wp-content/themes/weam/inc/enqueue.php
 * DOES: Registers and loads theme stylesheets, scripts and fonts, and passes runtime config
 *       (API base, logo base) to JavaScript.
 * HOLDS: Google Fonts link (swap for self-hosted files before launch), CSS in order, per-page
 *       JS, and the window.WEAM config object.
 */
defined('ABSPATH') || exit;

add_action('wp_enqueue_scripts', function () {
    $ver = wp_get_theme()->get('Version');
    $uri = get_template_directory_uri() . '/assets';

    // TODO(phase-1): replace with self-hosted woff2 in assets/fonts to avoid third-party requests.
    wp_enqueue_style('weam-fonts', 'https://fonts.googleapis.com/css2?family=Anton&family=Montserrat:wght@500;600;700;800&display=swap', [], null);
    wp_enqueue_style('weam-tokens', "$uri/css/tokens.css", ['weam-fonts'], $ver);
    wp_enqueue_style('weam-base', "$uri/css/base.css", ['weam-tokens'], $ver);
    wp_enqueue_style('weam-sections', "$uri/css/sections.css", ['weam-base'], $ver);
    if (is_front_page()) {
        wp_enqueue_style('weam-hero', "$uri/css/hero.css", ['weam-base'], $ver);
        wp_enqueue_script('weam-hero', "$uri/js/hero.js", [], $ver, true);
        wp_enqueue_script('weam-calculator', "$uri/js/calculator.js", [], $ver, true);
    }
    wp_enqueue_script('weam-tracking', "$uri/js/tracking.js", [], $ver, true);
    wp_enqueue_script('weam-forms', "$uri/js/forms.js", [], $ver, true);
    wp_enqueue_script('weam-integrations', "$uri/js/integrations.js", [], $ver, true);

    wp_add_inline_script('weam-tracking', 'window.WEAM=' . wp_json_encode([
        'apiBase'  => apply_filters('weam_api_base', '/api/v1'),
        'logoBase' => "$uri/logos",
    ]) . ';', 'before');
});

add_action('after_setup_theme', function () {
    add_theme_support('title-tag');
    add_theme_support('post-thumbnails');
    add_theme_support('html5', ['search-form', 'gallery', 'caption', 'script', 'style']);
    register_nav_menus(['primary' => 'Primary menu', 'footer' => 'Footer menu']);
});
