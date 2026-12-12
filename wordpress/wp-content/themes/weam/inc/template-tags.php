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


/**
 * A small decorative chart for a command card, picked by position (decorative: the number beside it carries the meaning).
 * 0 royalty: reported vs system vs deposits, 1 books: entities closed, 2 radar: ranked units, 3 unbilled: weekly bars with one flagged,
 * 4 fund: a full ring, 5 AI CFO: 13-week cash line.
 */
function weam_card_chart(int $i): string {
    $svg = static fn (string $inner, string $label): string => '<svg class="cardchart" viewBox="0 0 160 52" role="img" aria-label="' . esc_attr($label) . '" focusable="false">' . $inner . '</svg>';
    switch ($i % 6) {
        case 0:
            return $svg('<line x1="4" y1="48" x2="156" y2="48" class="cc-axis"/><rect x="14" y="14" width="30" height="34" class="cc-b"/><rect x="62" y="6" width="30" height="42" class="cc-a"/><rect x="110" y="6" width="30" height="42" class="cc-a"/><path d="M14 10h30" class="cc-flag"/><text x="29" y="60" class="cc-t">Reported</text>', 'Chart: the reported figure is lower than the system figure and the deposits');
        case 1:
            $r = '';
            foreach ([0, 1, 2, 3, 4, 5] as $k) { $r .= '<rect x="' . (6 + $k * 25) . '" y="8" width="20" height="36" class="' . ($k < 5 ? 'cc-a' : 'cc-b') . '"/><path d="M' . (11 + $k * 25) . ' 26l4 4 7-8" class="cc-tick"/>'; }
            return $svg($r, 'Chart: five of six entities closed');
        case 2:
            $r = '';
            foreach ([140, 118, 96, 74, 52] as $k => $w) { $r .= '<rect x="4" y="' . (4 + $k * 9.5) . '" width="' . $w . '" height="6.5" class="' . ($k === 0 ? 'cc-a' : 'cc-b') . '"/>'; }
            return $svg($r, 'Chart: units ranked from highest to lowest');
        case 3:
            $r = ''; foreach ([14, 20, 11, 34, 16, 24] as $k => $h) { $r .= '<rect x="' . (8 + $k * 25) . '" y="' . (48 - $h) . '" width="18" height="' . $h . '" class="' . ($k === 3 ? 'cc-flagfill' : 'cc-b') . '"/>'; }
            return $svg('<line x1="4" y1="48" x2="156" y2="48" class="cc-axis"/>' . $r, 'Chart: weekly unbilled work with one week well above the rest');
        case 4:
            return $svg('<circle cx="26" cy="26" r="19" class="cc-ring0"/><circle cx="26" cy="26" r="19" class="cc-ring1" pathLength="100"/><text x="26" y="31" class="cc-t cc-t--c">0%</text><text x="60" y="22" class="cc-t cc-t--l">Fund cash</text><text x="60" y="38" class="cc-t cc-t--l cc-t--b">kept separate</text>', 'Ring chart: fund cash fully separate from operating cash');
        default:
            return $svg('<path d="M4 40L24 34L44 36L64 26L84 28L104 18L124 20L156 8V48H4Z" class="cc-area"/><path d="M4 40L24 34L44 36L64 26L84 28L104 18L124 20L156 8" class="cc-line"/><circle cx="156" cy="8" r="3.5" class="cc-dot"/>', 'Line chart: cash rising across the next 13 weeks');
    }
}
