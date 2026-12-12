<?php
/**
 * FILE: wordpress/wp-content/plugins/weam-core/weam-core.php
 * DOES: Plugin bootstrap: loads the plugin classes and registers them on WordPress hooks.
 * HOLDS: Plugin header, version constant, autoload of includes/*.php and the init sequence
 *       (settings, post types, shortcodes, REST proxy, schema, search titles, robots.txt, sitemap and llms.txt).
 */
/**
 * Plugin Name: Weam Core
 * Description: Business logic for the Weam site: settings, custom post types, shortcodes, signed REST proxy to the microservices, JSON-LD.
 * Version: 0.1.0
 * Requires PHP: 8.1
 */
defined('ABSPATH') || exit;

define('WEAM_CORE_VERSION', '0.1.0');
define('WEAM_CORE_DIR', plugin_dir_path(__FILE__));

foreach (['settings', 'cpt', 'shortcodes', 'rest-proxy', 'schema', 'seo', 'discovery', 'security'] as $f) {
    require_once WEAM_CORE_DIR . "includes/class-weam-$f.php";
}

add_action('plugins_loaded', function () {
    Weam_Settings::init();
    Weam_CPT::init();
    Weam_Shortcodes::init();
    Weam_REST_Proxy::init();
    Weam_Schema::init();
    Weam_SEO::init();
    Weam_Discovery::init();
    Weam_Security::init();
});
