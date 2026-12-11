<?php
/**
 * FILE: wordpress/wp-content/plugins/weam-core/includes/class-weam-settings.php
 * DOES: Adds Settings > Weam in wp-admin and stores gateway URL, shared secret and feature
 *       switches.
 * HOLDS: Options weam_gateway_url, weam_hmac_secret and weam_enable_assistant, read through
 *       Weam_Settings::get(). Secrets can also come from environment variables (preferred).
 */
defined('ABSPATH') || exit;

class Weam_Settings {
    const OPT = 'weam_settings';

    public static function init(): void {
        add_action('admin_menu', [__CLASS__, 'menu']);
        add_action('admin_init', [__CLASS__, 'register']);
    }

    /** Environment variables win over stored options so secrets never need to live in the database. */
    public static function get(string $key, $default = '') {
        $env = [
            'gateway_url' => 'WEAM_GATEWAY_URL',
            'hmac_secret' => 'WEAM_HMAC_SECRET',
        ];
        if (isset($env[$key]) && getenv($env[$key])) {
            return getenv($env[$key]);
        }
        $opts = get_option(self::OPT, []);
        return $opts[$key] ?? $default;
    }

    public static function menu(): void {
        add_options_page('Weam', 'Weam', 'manage_options', 'weam-settings', [__CLASS__, 'page']);
    }

    public static function register(): void {
        register_setting('weam', self::OPT, ['sanitize_callback' => function ($in) {
            return [
                'gateway_url'      => esc_url_raw($in['gateway_url'] ?? ''),
                'hmac_secret'      => sanitize_text_field($in['hmac_secret'] ?? ''),
                'enable_assistant' => empty($in['enable_assistant']) ? 0 : 1,
            ];
        }]);
    }

    public static function page(): void {
        $o = get_option(self::OPT, []); ?>
        <div class="wrap"><h1>Weam settings</h1>
        <form method="post" action="options.php"><?php settings_fields('weam'); ?>
          <table class="form-table">
            <tr><th>Gateway URL (server side)</th><td><input class="regular-text" name="<?php echo esc_attr(self::OPT); ?>[gateway_url]" value="<?php echo esc_attr($o['gateway_url'] ?? 'http://gateway'); ?>"></td></tr>
            <tr><th>HMAC secret</th><td><input class="regular-text" type="password" name="<?php echo esc_attr(self::OPT); ?>[hmac_secret]" value="<?php echo esc_attr($o['hmac_secret'] ?? ''); ?>"><p class="description">Prefer WEAM_HMAC_SECRET in the environment.</p></td></tr>
            <tr><th>AI assistant widget</th><td><label><input type="checkbox" name="<?php echo esc_attr(self::OPT); ?>[enable_assistant]" value="1" <?php checked(!empty($o['enable_assistant'])); ?>> Enabled</label></td></tr>
          </table><?php submit_button(); ?></form></div>
    <?php }
}
