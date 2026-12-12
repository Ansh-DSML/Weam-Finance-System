<?php
/**
 * FILE: wordpress/wp-content/themes/weam/inc/product-data.php
 * DOES: Supplies the content of the six product pages (/platform/<card>/) from the weam_module posts, with defaults when a field was never filled in.
 * HOLDS: weam_default_product_pages() (lede, before/after, feature matrix, demo table, sandbox flag per card), the line parsers behind the editor-friendly fields,
 *       weam_assistant_on() (the Settings > Weam switch), weam_product_page() (what the template shows; an editor's empty field means "show nothing", a missing field means "use the default"), and weam_product_meta()
 *       which turns the defaults into meta for the seeder. Demo figures are labelled demo data on the page and listed in docs/CLAIMS_REGISTER.md.
 */
defined('ABSPATH') || exit;

/** @return array<string,array<string,mixed>> card slug => fields */
function weam_default_product_pages(): array {
    return [
        'royalty-and-fee-engine' => [
            'lede' => 'Agreement rules turn every franchisee\'s reported sales into the royalty they owe. FinanceOS checks that figure against the job system and the bank, so a shortfall shows up in the period it happens.',
            'sandbox' => 'royalty',
            'before_after' => [
                ['Royalty rules live in contracts and spreadsheets', 'Agreement rules run as code: percent of gross, minimums, ramps, escalators'],
                ['Franchisees report their own sales and gaps surface at audit time', 'Reported sales are checked against the job system and bank deposits every period'],
                ['A variance means hunting through three exports', 'A variance is a flagged exception with the shortfall already worked out'],
                ['Fee invoices are built from a template and corrected later', 'Royalty, brand fund and tech fee are drafted together from the matched figures, for your team to approve'],
            ],
            'matrix' => [
                ['Agreement rules as code: percent of gross, minimums, ramps, escalators', 'both'],
                ['Three-way match: franchisee report, job system, bank and card deposits', 'both'],
                ['Missed-revenue and out-of-territory detection', 'both'],
                ['Royalty, brand fund and tech fee in one draft', 'both'],
                ['One-click audit evidence pack', 'both'],
                ['Approved drafts posted into the system you already run', 'large'],
                ['Receivables and cash application inside Weam\'s own ledger', 'small'],
            ],
        ],
        'books-ledger-and-payables' => [
            'lede' => 'A double-entry ledger for multi-entity franchise groups, with bills captured by AI and every entry traceable to its source. FinanceOS drafts; your team approves.',
            'before_after' => [
                ['Month-end close lives in a spreadsheet of checklists', 'A close checklist for each entity, with every open item in one list'],
                ['Duplicate and mistyped vendor bills reach the approver', 'Bills are captured, coded and checked for duplicates before approval'],
                ['Intercompany balances are matched by hand', 'Intercompany entries are matched and eliminated by rule'],
                ['When the CPA asks for support, someone goes digging', 'Every entry links to its source document'],
            ],
            'matrix' => [
                ['Double-entry ledger with intercompany eliminations', 'small'],
                ['AI bill capture and duplicate detection', 'both'],
                ['Sales-tax nexus tracking and CPA-ready tax vault', 'small'],
                ['Inventory and COGS (FIFO or average)', 'small'],
                ['Every entry linked to its source document', 'both'],
                ['Bill review that feeds the accounting system you already run', 'large'],
            ],
            'demo_title' => 'Month-end close for three entities',
            'demo_note' => 'Demo data, not customer results.',
            'demo' => [
                ['Entity', 'Bank reconciliation', 'Intercompany', 'Bills awaiting approval', 'Close status'],
                ['Austin Services LLC', 'Done', 'Matched', '3', 'Ready to review'],
                ['Dallas Services LLC', 'Done', '1 open item', '5', 'In progress'],
                ['Brand Fund Inc.', 'Done', 'Matched', '0', 'Closed'],
            ],
        ],
        'network-radar' => [
            'lede' => 'See every unit on one footing: books mapped to a common structure, units ranked against their peers, and early-warning flags before a problem becomes a missed payment.',
            'before_after' => [
                ['Each franchisee\'s books look different', 'Charts of accounts are mapped to one structure'],
                ['Performance is a ranking someone builds by hand each quarter', 'Units are ranked continuously, with peer percentiles'],
                ['Trouble is noticed after a missed payment', 'Early-warning triggers flag margin, returned drafts and expiries'],
                ['The Item 19 data is assembled from scratch', 'The Item 19 data pack is built from the same data, with an audit trail'],
            ],
            'matrix' => [
                ['Chart-of-accounts mapping across QuickBooks, Xero, Sage', 'large'],
                ['Item 19 data-pack builder with audit trail', 'both'],
                ['Peer percentile benchmarks for franchisees', 'both'],
                ['Early-warning triggers: margin, returned drafts, expiries', 'both'],
                ['Franchisee portal', 'both'],
            ],
            'demo_title' => 'Units ranked by health score',
            'demo_note' => 'Demo data, not customer results. The top three and bottom three of 140 demo units.',
            'demo' => [
                ['Rank', 'Unit', 'Health score', 'Royalty trend', 'Early warning'],
                ['1', 'Unit 112', 'meter:94', 'Up', 'None'],
                ['2', 'Unit 047', 'meter:91', 'Steady', 'None'],
                ['3', 'Unit 023', 'meter:88', 'Up', 'None'],
                ['138', 'Unit 081', 'meter:41', 'Down', 'Margin below peers'],
                ['139', 'Unit 009', 'meter:36', 'Down', 'Two returned drafts'],
                ['140', 'Unit 064', 'meter:29', 'Down', 'Insurance expires in 12 days'],
            ],
        ],
        'unbilled-work-and-job-margin' => [
            'lede' => 'Work that is finished but never invoiced is revenue that never arrives. FinanceOS finds it, shows how long it has waited, and drafts the invoice for your team to approve.',
            'before_after' => [
                ['Finished jobs wait for someone to invoice them', 'Completed-not-invoiced jobs are flagged with their age and amount'],
                ['Job margin is known after the quarter closes', 'Estimate against actual cost is visible while the job runs'],
                ['Invoices are typed up from technician notes', 'Invoices are drafted from the notes, for your team to approve'],
                ['Deferred revenue is tracked in spreadsheets', 'ASC 606 schedules are generated for you to review'],
            ],
            'matrix' => [
                ['Completed-not-invoiced detection', 'both'],
                ['Estimate vs actual job costing', 'both'],
                ['Invoices drafted from technician notes', 'both'],
                ['ASC 606 deferred revenue schedules', 'small'],
                ['Jobs read from the field-service system you already run', 'large'],
            ],
            'demo_title' => 'Completed but not invoiced',
            'demo_note' => 'Demo data, not customer results. The six jobs below add up to $42,800.',
            'demo' => [
                ['Job', 'Completed', 'Days unbilled', 'Amount'],
                ['Job 4471', 'Oct 2', '41', '$9,400'],
                ['Job 4519', 'Oct 9', '34', '$8,250'],
                ['Job 4533', 'Oct 14', '29', '$7,100'],
                ['Job 4560', 'Oct 19', '24', '$6,800'],
                ['Job 4602', 'Oct 24', '19', '$5,900'],
                ['Job 4618', 'Oct 28', '15', '$5,350'],
            ],
        ],
        'brand-fund-vault' => [
            'lede' => 'Brand fund money has rules: it stays separate, admin costs are capped, and local marketing has minimums. FinanceOS keeps the fund in its own sub-ledger and checks the rules as money moves.',
            'before_after' => [
                ['Brand fund money sits next to operating cash in the books', 'The fund has its own sub-ledger'],
                ['Admin caps and minimum spends are checked at year end', 'Admin-cap alerts and local marketing minimums are checked as spending happens'],
                ['Who changed what is reconstructed from emails', 'An immutable audit log and segregation of duties show it'],
                ['Ad spend and revenue live in different places', 'Ad spend is linked to booked revenue'],
            ],
            'matrix' => [
                ['Segregated fund sub-ledger with admin-cap alerts', 'both'],
                ['Local marketing minimum compliance', 'both'],
                ['Immutable audit log and segregation of duties', 'both'],
                ['Ad spend linked to booked revenue', 'both'],
                ['Fund accounting inside Weam\'s own ledger', 'small'],
                ['Fund balances read from the system you already run', 'large'],
            ],
            'demo_title' => 'Funds kept apart',
            'demo_note' => 'Demo data, not customer results.',
            'demo' => [
                ['Fund', 'Balance', 'Admin cap used', 'Local marketing minimum'],
                ['National brand fund', '$184,200', 'meter:62', 'Met'],
                ['Regional co-op, South', '$41,750', 'meter:88', 'At risk: 2 units below minimum'],
                ['Technology fund', '$29,300', 'meter:35', 'Met'],
            ],
        ],
        'ai-cfo-assistant' => [
            'widget' => 'assistant',
            'lede' => 'Ask a finance question in plain English and get an answer with the transactions behind it. Forecasts and what-if scenarios come from the same data, and your team decides what happens next.',
            'before_after' => [
                ['Answers wait for an analyst\'s free afternoon', 'Ask in plain English and get an answer with the transactions behind it'],
                ['Cash forecasts are rebuilt in spreadsheets', 'A rolling cash forecast updates as the data does'],
                ['A what-if question means building a new model', 'Fee changes, new-unit ramps and buyouts run as scenarios'],
                ['Payroll and the ledger are compared at close', 'Payroll is reconciled to the ledger on a schedule'],
            ],
            'matrix' => [
                ['Plain-English questions with cited transactions', 'both'],
                ['Rolling cash forecast', 'both'],
                ['What-if: fee changes, new-unit ramps, buyouts', 'both'],
                ['Payroll-to-ledger reconciliation', 'both'],
                ['Answers drawn from the systems you already run', 'large'],
                ['Answers drawn from Weam\'s own ledger', 'small'],
            ],
            'demo_title' => 'Three questions, answered',
            'demo_note' => 'A hand-written demo conversation, not live output.',
            'demo' => [
                ['You ask', 'FinanceOS answers', 'Sources cited'],
                ['Which units paid royalties below their minimum last month?', 'Three units. Unit 064 has the largest gap.', 'Three royalty statements, three bank deposits'],
                ['What happens to cash if we cut the tech fee by 10%?', 'A draft scenario shows cash falling in the later weeks. Open it to review the assumptions.', 'Fee schedule, cash forecast'],
                ['Why did Unit 112\'s margin move?', 'Labour cost rose after two new hires; the job mix did not change.', 'Payroll ledger, job costing report'],
            ],
        ],
    ];
}

/** "left | right" lines to [[left, right], ...]. A line without a separator is dropped. */
function weam_parse_pairs(string $text): array {
    $out = [];
    foreach (preg_split('/\R/', $text) ?: [] as $line) {
        $parts = array_map('trim', explode('|', $line, 2));
        if (count($parts) === 2 && $parts[0] !== '' && $parts[1] !== '') { $out[] = $parts; }
    }
    return $out;
}

/** "Feature | small|large|both" lines to [[feature, tier], ...]; a missing or unknown tier means both. */
function weam_parse_matrix(string $text): array {
    $out = [];
    foreach (preg_split('/\R/', $text) ?: [] as $line) {
        $line = trim($line);
        if ($line === '') { continue; }
        $cut = strrpos($line, '|');
        $tier = $cut === false ? '' : strtolower(trim(substr($line, $cut + 1)));
        if (in_array($tier, ['small', 'large', 'both'], true)) { $feature = trim(substr($line, 0, $cut)); } else { $feature = $line; $tier = 'both'; }
        if ($feature !== '') { $out[] = [$feature, $tier]; }
    }
    return $out;
}

/** Lines of cells separated by |; the first line is the header. Rows are padded or cut to the header's width. @return array{columns:string[],rows:string[][]} */
function weam_parse_demo(string $text): array {
    $lines = array_values(array_filter(array_map('trim', preg_split('/\R/', $text) ?: []), static fn($l) => $l !== ''));
    if (count($lines) < 2) { return ['columns' => [], 'rows' => []]; }
    $cells = static fn(string $l): array => array_map('trim', explode('|', $l));
    $columns = $cells($lines[0]);
    $rows = [];
    foreach (array_slice($lines, 1, 12) as $l) { $rows[] = array_slice(array_pad($cells($l), count($columns), ''), 0, count($columns)); }
    return ['columns' => $columns, 'rows' => $rows];
}

/** Defaults as the text the meta boxes hold (used by the seeder). @return array<string,string> */
function weam_product_meta(array $d): array {
    $pairs = static fn(array $rows): string => implode("\n", array_map(static fn($r) => $r[0] . ' | ' . $r[1], $rows));
    $demo  = static fn(array $rows): string => implode("\n", array_map(static fn($r) => implode(' | ', $r), $rows));
    return array_filter([
        '_weam_sandbox'      => (string) ($d['sandbox'] ?? ''),
        '_weam_widget'       => (string) ($d['widget'] ?? ''),
        '_weam_before_after' => $pairs($d['before_after'] ?? []),
        '_weam_matrix'       => $pairs($d['matrix'] ?? []),
        '_weam_demo_title'   => (string) ($d['demo_title'] ?? ''),
        '_weam_demo_note'    => (string) ($d['demo_note'] ?? ''),
        '_weam_demo'         => $demo($d['demo'] ?? []),
    ], static fn($v) => $v !== '');
}

/**
 * Everything a product page shows. A field the editor never touched falls back to the default for that card; a field the editor emptied stays empty
 * (so the block disappears instead of coming back).
 * @return array{lede:string,sandbox:string,widget:string,before_after:array,matrix:array,demo:array{columns:string[],rows:string[][]},demo_title:string,demo_note:string,kpi:string,mods:string}
 */
function weam_product_page(WP_Post $p): array {
    $defaults = weam_product_meta(weam_default_product_pages()[$p->post_name] ?? []);
    $get = static function (string $key) use ($p, $defaults): string {
        return metadata_exists('post', $p->ID, $key) ? (string) get_post_meta($p->ID, $key, true) : (string) ($defaults[$key] ?? '');
    };
    $lede = trim(wp_strip_all_tags((string) $p->post_excerpt)) ?: (string) (weam_default_product_pages()[$p->post_name]['lede'] ?? '');
    return [
        'lede' => $lede,
        'sandbox' => $get('_weam_sandbox') === 'royalty' ? 'royalty' : '',
        'widget' => $get('_weam_widget') === 'assistant' ? 'assistant' : '',
        'before_after' => weam_parse_pairs($get('_weam_before_after')),
        'matrix' => weam_parse_matrix($get('_weam_matrix')),
        'demo' => weam_parse_demo($get('_weam_demo')),
        'demo_title' => $get('_weam_demo_title'),
        'demo_note' => $get('_weam_demo_note'),
        'kpi' => (string) get_post_meta($p->ID, '_weam_kpi', true),
        'mods' => (string) get_post_meta($p->ID, '_weam_mods', true),
    ];
}

/** The Ask FinanceOS switch (Settings > Weam). Off unless someone turns it on: it stays off in production until the live-mode evaluation (Task 8.3) is signed off. */
function weam_assistant_on(): bool {
    return class_exists('Weam_Settings') && !empty(Weam_Settings::get('enable_assistant'));
}

/** One demo table cell: "meter:NN" becomes a labelled meter plus the number (never colour alone). */
function weam_demo_cell(string $cell, string $column): string {
    if (preg_match('/^meter:(\d{1,3})$/', $cell, $m) && (int) $m[1] <= 100) {
        return sprintf('<meter min="0" max="100" value="%1$d" aria-label="%2$s: %1$d out of 100"></meter> <span class="demo__num">%1$d</span>', (int) $m[1], esc_attr($column));
    }
    return esc_html($cell);
}
