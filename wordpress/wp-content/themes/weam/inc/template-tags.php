<?php
/**
 * FILE: wordpress/wp-content/themes/weam/inc/template-tags.php
 * DOES: Small helpers that print the two site-wide calls to action so labels and URLs live in
 *       exactly one place.
 * HOLDS: weam_cta_url(), weam_cta('book'|'pilot', $where), weam_ctas($where) and weam_booking_url() (the scheduling link, empty unless a valid https URL is set).
 */
defined('ABSPATH') || exit;

function weam_cta_url(string $which): string {
    return $which === 'pilot' ? home_url('/request-a-pilot/') : home_url('/book-a-call/');
}

/** Print one of the only two CTAs. $where is a tracking label (hero, nav, calc, footer...). */
function weam_cta(string $which, string $where = '', string $extra_class = ''): void {
    $label = $which === 'pilot' ? 'Request a pilot' : 'Book a call';
    $cls   = $which === 'pilot' ? 'btn--pilot' : 'btn--book';
    printf(
        '<a class="btn %1$s %2$s" href="%3$s" data-cta="%4$s" data-where="%5$s">%6$s</a>',
        esc_attr($cls), esc_attr($extra_class), esc_url(weam_cta_url($which)), esc_attr($which), esc_attr($where), esc_html($label)
    );
}

function weam_ctas(string $where = '', string $extra_class = ''): void {
    weam_cta('book', $where, $extra_class);
    weam_cta('pilot', $where, $extra_class);
}

/** The scheduling tool link (WEAM_BOOKING_URL, or Settings > Weam). Only https links are used; anything else means "no booking link". */
function weam_booking_url(): string {
    $url = class_exists('Weam_Settings') ? (string) Weam_Settings::get('booking_url') : (string) getenv('WEAM_BOOKING_URL');
    $url = esc_url_raw(trim($url), ['https']);
    return $url;
}
