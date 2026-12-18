<?php
/**
 * FILE: wordpress/wp-content/themes/weam/functions.php
 * DOES: Theme entry point: loads the include files that register assets, helpers and data.
 * HOLDS: require_once lines only. Business logic belongs in the weam-core plugin, not here.
 */
defined('ABSPATH') || exit;

$weam_inc = get_template_directory() . '/inc/';
foreach (['enqueue', 'template-tags', 'logo-helper', 'hero-data', 'content-data', 'product-data', 'page-data', 'plan-data', 'catalogue', 'integration-cards'] as $f) {
    require_once $weam_inc . $f . '.php';
}
