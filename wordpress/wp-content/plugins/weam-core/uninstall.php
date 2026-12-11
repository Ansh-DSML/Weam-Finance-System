<?php
/**
 * FILE: wordpress/wp-content/plugins/weam-core/uninstall.php
 * DOES: Runs when the plugin is deleted: removes its stored options.
 * HOLDS: delete_option('weam_settings').
 */
defined('WP_UNINSTALL_PLUGIN') || exit;
delete_option('weam_settings');
