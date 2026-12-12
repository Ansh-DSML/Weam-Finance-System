<?php
/**
 * FILE: wordpress/wp-content/plugins/weam-core/includes/class-weam-settings.php
 * DOES: Adds Settings > Weam in wp-admin and stores gateway URL, shared secret and feature
 *       switches.
 * HOLDS: Options gateway URL, HMAC secret, booking link and the assistant switch, read through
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
            'booking_url' => 'WEAM_BOOKING_URL',
            'contact_email' => 'WEAM_CONTACT_EMAIL',
            'postal_address' => 'WEAM_POSTAL_ADDRESS',
            'ga_measurement_id' => 'GA_MEASUREMENT_ID',
            'csp_mode' => 'WEAM_CSP_MODE',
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
                'booking_url'      => esc_url_raw($in['booking_url'] ?? '', ['https']),
                'contact_email'    => sanitize_email($in['contact_email'] ?? ''),
                'postal_address'   => sanitize_textarea_field($in['postal_address'] ?? ''),
                'ai_crawlers'      => isset(Weam_Discovery::POLICIES[$in['ai_crawlers'] ?? '']) ? $in['ai_crawlers'] : 'allow',
                'ga_measurement_id' => preg_match('/^G-[A-Z0-9]{6,14}$/', strtoupper(trim((string) ($in['ga_measurement_id'] ?? '')))) ? strtoupper(trim((string) $in['ga_measurement_id'])) : '',
                'csp_mode'         => isset(Weam_Security::MODES[$in['csp_mode'] ?? '']) ? $in['csp_mode'] : 'enforce',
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
            <tr><th>Booking link</th><td><input class="regular-text" type="url" name="<?php echo esc_attr(self::OPT); ?>[booking_url]" value="<?php echo esc_attr($o['booking_url'] ?? ''); ?>" placeholder="https://"><p class="description">Scheduling page (https). Shown on the Book a call page and after a request. Leave empty for none. WEAM_BOOKING_URL in the environment wins.</p></td></tr>
            <tr><th>Contact email</th><td><input class="regular-text" type="email" name="<?php echo esc_attr(self::OPT); ?>[contact_email]" value="<?php echo esc_attr($o['contact_email'] ?? ''); ?>"><p class="description">Shown on the About page and as the security contact. Leave empty to show nothing.</p></td></tr>
            <tr><th>Postal address</th><td><textarea class="large-text" rows="3" name="<?php echo esc_attr(self::OPT); ?>[postal_address]"><?php echo esc_textarea($o['postal_address'] ?? ''); ?></textarea><p class="description">Shown on the About page. Leave empty to show nothing: no address is invented.</p></td></tr>
            <tr><th>AI crawlers (robots.txt)</th><td><select name="<?php echo esc_attr(self::OPT); ?>[ai_crawlers]"><?php foreach (Weam_Discovery::POLICIES as $k => $label) { printf('<option value="%s"%s>%s</option>', esc_attr($k), selected($o['ai_crawlers'] ?? 'allow', $k, false), esc_html($label)); } ?></select><p class="description">A business decision. Allowing answer engines lets assistants read and cite the public pages; training crawlers collect pages to train models.</p></td></tr>
            <tr><th>Google Analytics ID</th><td><input class="regular-text" name="<?php echo esc_attr(self::OPT); ?>[ga_measurement_id]" value="<?php echo esc_attr($o['ga_measurement_id'] ?? ''); ?>" placeholder="G-XXXXXXXXXX"><p class="description">Optional. Loaded only after a visitor accepts tracking. Leave empty to use only the site's own anonymous counts.</p></td></tr>
            <tr><th>Content Security Policy</th><td><select name="<?php echo esc_attr(self::OPT); ?>[csp_mode]"><?php foreach (Weam_Security::MODES as $k => $label) { printf('<option value="%s"%s>%s</option>', esc_attr($k), selected($o['csp_mode'] ?? 'enforce', $k, false), esc_html($label)); } ?></select><p class="description">Which scripts and styles browsers may run on the public site. Use "Report only" for a day when adding a new outside service, then switch back to Enforce. WEAM_CSP_MODE overrides this.</p></td></tr>
            <tr><th>AI assistant widget</th><td><label><input type="checkbox" name="<?php echo esc_attr(self::OPT); ?>[enable_assistant]" value="1" <?php checked(!empty($o['enable_assistant'])); ?>> Enabled</label><p class="description">Shows Ask FinanceOS on the AI CFO assistant page (demo data only). Keep it off in production until the live-mode evaluation is signed off.</p></td></tr>
          </table><?php submit_button(); ?></form></div>
    <?php }
}
