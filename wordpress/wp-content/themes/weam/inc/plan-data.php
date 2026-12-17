<?php
/**
 * FILE: wordpress/wp-content/themes/weam/inc/plan-data.php
 * DOES: The numbers and the short words behind the animated scenes on the two plan pages (up to 100 locations, over 100 locations).
 * HOLDS: The stack-cost model for the small plan (six kinds of tool, an EXAMPLE monthly price per location for each, locations x price x 12), the connection count (k tools make k(k-1)/2 pairs),
 *       the mesh geometry, the attention model for the large plan (reviewers x hours x 60 minutes, spread over the locations, and what a proper look costs), the demo ranking rows and the four
 *       before-and-after words of the outcome board. The browser scripts (plan-small.js, plan-large.js) repeat the same arithmetic when a visitor moves a slider; the page is printed with the default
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
 * How far a fixed review team gets. Capacity is minutes a month; a proper look costs $minutes; the rest of the network gets none.
 * With a layer that checks every location, the same capacity goes to the flagged ones only.
 * @return array{capacity:int,seen:int,missed:int,flagged:int,each:int}
 */
function weam_attention(int $locations, int $people, int $hours, int $minutes, int $flag): array {
    $locations = max(1, $locations);
    $minutes   = max(1, $minutes);
    $capacity  = max(0, $people) * max(0, $hours) * 60;
    $seen      = min($locations, intdiv($capacity, $minutes));
    $flagged   = max(1, (int) ceil($locations * max(1, $flag) / 100));
    return ['capacity' => $capacity, 'seen' => $seen, 'missed' => $locations - $seen, 'flagged' => $flagged, 'each' => intdiv($capacity, $flagged)];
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
