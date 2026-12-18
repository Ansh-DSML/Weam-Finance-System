<?php
/**
 * FILE: wordpress/wp-content/themes/weam/inc/plan-data.php
 * DOES: The numbers, the line icons and the short words behind the animated scenes on the two plan pages (up to 100 locations, over 100 locations).
 * HOLDS: The stack-cost model for the small plan (six kinds of tool, an EXAMPLE monthly price per location for each, locations x price x 12), the connection count (k tools make k(k-1)/2 pairs),
 *       the mesh geometry, the review-load model for the large plan (looking at every location by hand costs locations x minutes; what a fixed team covers; how many people that takes; how
 *       much of the time lands on locations with nothing wrong), the demo ranking rows, the four before-and-after words of the outcome board, the headline word splitter and the eight small
 *       line icons that sit beside the problem lines. The browser scripts (plan-small.js, plan-large.js) repeat the same arithmetic when a visitor moves a slider; the page is printed with the default
 *       answer already in it, and tests/qa/test_plans.py computes both sides and fails if they ever differ. Every figure here is an assumption chosen by us and listed in docs/CLAIMS_REGISTER.md
 *       rows 46 to 49; none of them is a measured result, and the scenes say so next to the numbers.
 */
defined('ABSPATH') || exit;

/** Six kinds of tool a growing network ends up paying for, with an EXAMPLE price per location per month (claims register row 46). Not a quote and nobody's list price. */
function weam_stack_tools(): array {
    return [
        ['ledger',  'Books and ledger',        22],
        ['bills',   'Bill pay and approvals',  16],
        ['invoice', 'Invoicing and billing',   12],
        ['royalty', 'Royalty tracking',        19],
        ['report',  'Reporting',               14],
        ['bank',    'Bank reconciliation',      9],
    ];
}

function weam_stack_default_locations(): int {
    return 40;
}

/** @return array{lines:array<string,int>,month:int,year:int} each line is price x locations; the year is twelve months of the total */
function weam_stack_total(int $locations, ?array $prices = null): array {
    $lines = [];
    foreach (weam_stack_tools() as [$key, , $price]) {
        $p = $prices[$key] ?? $price;
        $lines[$key] = max(0, (int) $p) * max(0, $locations);
    }
    $month = array_sum($lines);
    return ['lines' => $lines, 'month' => $month, 'year' => $month * 12];
}

/** k tools can disagree in pairs: k x (k - 1) / 2 places where two numbers have to be kept in step. */
function weam_mesh_pairs(int $tools): int {
    return intdiv(max(0, $tools) * (max(0, $tools) - 1), 2);
}

function weam_mesh_names(): array {
    return ['Books', 'Bill pay', 'Invoicing', 'Royalties', 'Reporting', 'Bank feeds', 'Expenses', 'Payroll file', 'Tax prep'];
}

function weam_mesh_default_tools(): int {
    return 6;
}

/** Where tool $i of $k sits: on a circle in a 100 x 100 box, first one at the top, one decimal. plan-small.js uses the same formula. */
function weam_mesh_point(int $i, int $k): array {
    $a = -M_PI / 2 + 2 * M_PI * $i / max(1, $k);
    return [round(50 + 36 * cos($a), 1), round(50 + 36 * sin($a), 1)];
}

/** The four rows of the outcome board: what it is, how it reads today, how it reads once one system runs it. Words only, no figure. */
function weam_flap_rows(): array {
    return [
        ['Sets of books', 'Many', 'One'],
        ['Royalty checks', 'By hand', 'Automatic'],
        ['Unbilled jobs', 'Unseen', 'Flagged'],
        ['Gaps', 'Found late', 'Owned'],
    ];
}

/** Defaults of the attention model (claims register row 48): three reviewers, forty review hours each a month, thirty minutes for a proper look, one location in ten with something to look at. */
function weam_attention_defaults(): array {
    return ['locations' => 300, 'people' => 3, 'hours' => 40, 'minutes' => 30, 'flag' => 10];
}

/**
 * The load of looking at every location by hand, and what a fixed team can cover. A proper look costs $minutes per location per month, so looking at all of them costs locations x minutes, whatever
 * the size of the team: more locations means more people, in a straight line. Most of that time lands on locations with nothing wrong ($flag percent have a gap). With a layer that checks every
 * location first, the same team's hours go to the flagged ones only (the dial uses `each`).
 * @return array{capacity:int,flagged:int,each:int,need_hours:int,team_hours:int,people_needed:int,idle_hours:int}
 *         capacity and `each` are minutes; the *_hours values are whole hours; people_needed rounds up.
 */
function weam_attention(int $locations, int $people, int $hours, int $minutes, int $flag): array {
    $locations = max(1, $locations);
    $minutes   = max(1, $minutes);
    $hours     = max(0, $hours);
    $capacity  = max(0, $people) * $hours * 60;
    $need      = $locations * $minutes;
    $flagged   = max(1, (int) ceil($locations * max(1, $flag) / 100));
    return [
        'capacity'      => $capacity,
        'flagged'       => $flagged,
        'each'          => intdiv($capacity, $flagged),
        'need_hours'    => (int) ceil($need / 60),
        'team_hours'    => max(0, $people) * $hours,
        'people_needed' => $hours > 0 ? (int) ceil($need / ($hours * 60)) : 0,
        'idle_hours'    => (int) round(max(0, $locations - $flagged) * $minutes / 60),
    ];
}

/** Eight example units for the ranking scene, already in finished order: three with a gap (largest first), then five that match. Demo data (claims register row 49). from = the slot each row starts in. */
function weam_rank_rows(): array {
    return [
        ['Unit 214', 'Deposit short',  92, 'Finance lead',  4],
        ['Unit 087', 'Reported low',   64, 'Data lead',     1],
        ['Unit 331', 'Unbilled jobs',  41, 'Regional ops',  6],
        ['Unit 120', 'Matched',         0, '',              0],
        ['Unit 402', 'Matched',         0, '',              3],
        ['Unit 058', 'Matched',         0, '',              7],
        ['Unit 276', 'Matched',         0, '',              2],
        ['Unit 149', 'Matched',         0, '',              5],
    ];
}

/**
 * The dial of the large plan: 300 minutes is a full sweep of 270 degrees. Returns the arc length on a 0 to 100 scale and the two ends of the tick that marks the "proper look" minutes (radius 84 to 104 around 100,100).
 * plan-large.js draws the same shapes when a visitor changes a number.
 * @return array{0:float|int,1:float,2:float,3:float,4:float}
 */
function weam_gauge_geometry(int $each, int $look): array {
    $v   = min(100, max(0, round($each / 3, 1)));
    $a   = deg2rad(135 + 270 * min(1, max(0, $look / 300)));
    return [$v, round(100 + 84 * cos($a), 1), round(100 + 84 * sin($a), 1), round(100 + 104 * cos($a), 1), round(100 + 104 * sin($a), 1)];
}

/** "$44,160" from 44160. */
function weam_usd(int $n): string {
    return '$' . number_format($n);
}

/** "One finance system" as one span per word, so the headline can land word by word (plans.css gives each span its own delay). The spaces stay between the spans, so reading and copying are unchanged. */
function weam_words(string $text): string {
    $out = [];
    foreach (preg_split('/\s+/', trim($text)) ?: [] as $w) {
        $out[] = '<span class="w">' . esc_html($w) . '</span>';
    }
    return implode(' ', $out);
}

/**
 * Four small line icons for the problem lines of a plan page, in the order of the lines. They are drawn, not pictures: stroke in the text colour, one yellow fill, no figure, no claim. plans.css moves them once when the
 * list is first seen (the stack spreads, the lines draw, the bars grow to different heights, the clock runs; the quadrants slip out of line, the bars refuse to align, the scale tips, the coin rolls away).
 * @return list<string> inline SVG, four of them
 */
function weam_pain_icons(string $set): array {
    $o = '<svg class="pic pic--%s" viewBox="0 0 48 48" aria-hidden="true" focusable="false">%s</svg>';
    if ($set === 'small') {
        return [
            sprintf($o, 'stack', '<rect class="pic-y" x="9" y="28" width="26" height="12" rx="4"/><rect class="pic-y" x="13" y="19" width="26" height="12" rx="4"/><rect class="pic-y" x="17" y="10" width="26" height="12" rx="4"/>'),
            sprintf($o, 'sheet', '<rect x="10" y="6" width="26" height="36" rx="5"/><path class="pic-l" d="M16 16h14M16 23h14M16 30h8" pathLength="1"/><path class="pic-y" d="M34 34l7-7 3 3-7 7-4 1z"/>'),
            sprintf($o, 'bars', '<rect class="pic-b" x="8" y="12" width="9" height="28" rx="3"/><rect class="pic-b pic-y" x="20" y="12" width="9" height="28" rx="3"/><rect class="pic-b" x="32" y="12" width="9" height="28" rx="3"/>'),
            sprintf($o, 'clock', '<circle cx="24" cy="25" r="16"/><path class="pic-hand" d="M24 25V14" pathLength="1"/><path class="pic-hand2" d="M24 25l8 4" pathLength="1"/><path d="M19 5h10"/>'),
        ];
    }
    return [
        sprintf($o, 'quad', '<rect x="7" y="7" width="15" height="15" rx="4"/><rect class="pic-slip" x="26" y="7" width="15" height="15" rx="4"/><rect x="7" y="26" width="15" height="15" rx="4"/><rect class="pic-y" x="26" y="26" width="15" height="15" rx="4"/>'),
        sprintf($o, 'rows', '<rect x="6" y="9" width="30" height="8" rx="3"/><rect class="pic-r2 pic-y" x="12" y="20" width="30" height="8" rx="3"/><rect class="pic-r3" x="8" y="31" width="30" height="8" rx="3"/>'),
        sprintf($o, 'scale', '<path d="M24 8v32M14 40h20"/><g class="pic-beam"><path d="M9 14h30"/><path d="M9 14l-5 12h10zM39 14l-5 12h10z"/><path class="pic-y" d="M4 26h10l-2 4H6zM34 26h10l-2 4h-6z"/></g>'),
        sprintf($o, 'coin', '<rect x="5" y="30" width="38" height="10" rx="4"/><g class="pic-coin"><circle class="pic-y" cx="17" cy="19" r="9"/><path d="M17 15v8M14 19h6"/></g>'),
    ];
}

/** One of the four icons of weam_pain_icons(), or nothing for a line past the fourth (the page words can grow). */
function weam_pain_icon(string $set, int $i): string {
    return weam_pain_icons($set)[$i] ?? '';
}
