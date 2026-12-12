<?php
/**
 * FILE: wordpress/wp-content/themes/weam/inc/content-data.php
 * DOES: Supplies the copy and numbers for the home-page sections: from wp-admin posts when they exist, from the arrays below otherwise.
 * HOLDS: weam_command_cards() and weam_faq() (read weam_module / weam_faq posts, fall back to the defaults), the default arrays, leak strip stats,
 *       trust pillars, and weam_seed_content() which creates the posts from the defaults and fills in missing product page fields and card links (idempotent: never overwrites an editor's changes).
 *       Every number here is listed in docs/CLAIMS_REGISTER.md and must be verified before launch.
 */
defined('ABSPATH') || exit;

function weam_leak_stats(): array {
    return [
        ['big' => '$129,600', 'title' => 'a year of unreported royalty', 'note' => 'Illustrative: 120 units x $900K sales x 6% royalty x 2% under-reporting.'],
        ['big' => '3-way', 'title' => 'live match on every unit', 'note' => 'Franchisee report vs job system vs bank and card deposits.'],
        ['big' => 'Same day', 'title' => 'instead of a 30-day close', 'note' => 'Target for event-driven ingestion. Confirm per customer in the pilot.'],
    ];
}

function weam_default_command_cards(): array {
    return [
        ['title' => 'Royalty and fee engine', 'mods' => 'Royalty engine, franchisor receivables', 'kpi' => '$6,550 variance caught',
         'points' => ['Agreement rules as code: percent of gross, minimums, ramps, escalators', 'Missed-revenue and out-of-territory detection', 'Royalty, brand fund and tech fee in one draft', 'One-click audit evidence pack']],
        ['title' => 'Books, ledger and payables', 'mods' => 'General ledger, AP, tax readiness, inventory', 'kpi' => 'Multi-entity close',
         'points' => ['Double-entry ledger with intercompany eliminations', 'AI bill capture and duplicate detection', 'Sales-tax nexus tracking and CPA-ready tax vault', 'Inventory and COGS (FIFO or average)']],
        ['title' => 'Network radar', 'mods' => 'Reporting, health and risk, franchisee portal', 'kpi' => '140 units ranked',
         'points' => ['Chart-of-accounts mapping across QuickBooks, Xero, Sage', 'Item 19 data-pack builder with audit trail', 'Peer percentile benchmarks for franchisees', 'Early-warning triggers: margin, returned drafts, expiries']],
        ['title' => 'Unbilled work and job margin', 'mods' => 'Unbilled work, job costing, invoicing', 'kpi' => '$42,800 never invoiced',
         'points' => ['Completed-not-invoiced detection', 'Estimate vs actual job costing', 'Invoices drafted from technician notes', 'ASC 606 deferred revenue schedules']],
        ['title' => 'Brand fund vault', 'mods' => 'Ad and brand fund accounting, controls', 'kpi' => '0% commingling',
         'points' => ['Segregated fund sub-ledger with admin-cap alerts', 'Local marketing minimum compliance', 'Immutable audit log and segregation of duties', 'Ad spend linked to booked revenue']],
        ['title' => 'AI CFO assistant', 'mods' => 'AI assistant, BI, forecasting, payroll', 'kpi' => '13-week cash view',
         'points' => ['Plain-English questions with cited transactions', 'Rolling 13-week cash forecast', 'What-if: fee changes, new-unit ramps, buyouts', 'Payroll-to-ledger reconciliation']],
    ];
}

function weam_trust_pillars(): array {
    return [
        ['No unnoticed discrepancies', 'Every variance becomes an owned exception with an escalation clock. Differences are detected as the data arrives, not at month-end. Each alert stays tracked until someone closes it.'],
        ['Human-approved money movement', 'AI drafts journals, statements and notices. Your team holds the approval keys. Every answer shows its sources.'],
        ['Audit and CPA ready', 'Immutable logs and traceable lineage. Every figure traces back to its source record. Customer data is not used to train models.'],
    ];
}

function weam_default_faq(): array {
    // [question, answer, category]. Categories become the filter chips above the FAQ. Answers about limits follow the catalogue's "claims, limits and honest positioning".
    return [
        ['What is FinanceOS?', 'FinanceOS is finance software for brands that run many locations. It compares what each location reported, what the system recorded and what reached the bank, finds differences such as royalty shortfalls, and sends each one to a named owner. Up to 100 locations it can be your whole finance system; above that it sits on top of what you run.', 'General'],
        ['Do we have to replace QuickBooks, NetSuite or ServiceTitan?', 'No. Above 100 locations FinanceOS sits on top of the systems you already run. At 100 or fewer it can also be the full finance system.', 'Scope and tiers'],
        ['What does a pilot involve?', 'Three to five locations are connected read-only, history is back-filled, and you receive a real variance report. Timeline is confirmed on the call.', 'Scope and tiers'],
        ['Who approves money movement?', 'Always your team. FinanceOS drafts and flags; people approve.', 'Money and licences'],
        ['Where does our data live?', 'Hosting region and retention are set per customer. The Security and audit page explains how the product and this website handle data.', 'Data and security'],
        ['Can FinanceOS promise there will be no discrepancies?', 'No. What it does is detect discrepancies as the data arrives and turn each one into an owned, tracked exception, so there are no unnoticed discrepancies.', 'General'],
        ['How live is "live" data?', 'It depends on the source. Card processors and event feeds are near real time, bank aggregators can lag by hours to a day, and legacy or closed systems may export in batches. FinanceOS shows how fresh every feed is.', 'Data and security'],
        ['Will FinanceOS reduce our taxes?', 'It improves accuracy, finds missed deductions and credits for your CPA to review, and helps prevent penalties. Tax outcomes depend on each entity\'s facts and tax advice belongs with a CPA or tax advisor, so nothing here promises a reduction.', 'Tax and accounting'],
        ['Does FinanceOS move money, run payroll or file taxes itself?', 'No. Payment processing, ACH movement, banking, lending, payroll processing, tax filing and e-signature use licensed partners. FinanceOS orchestrates and reconciles; it is not the licensed party.', 'Money and licences'],
        ['Can FinanceOS read our franchisees\' bank or software data?', 'Only where your franchise agreement and the franchisee\'s consent allow it. Some agreements give the franchisor read access, some bar connecting outside tools, and some collect no financials at all. The data-access rights are mapped first, and the registry records which right permits which access.', 'Data and security'],
        ['What if a franchisee has no software or API?', 'They can send a templated spreadsheet, an email attachment or an SFTP file. It is parsed and validated, with rejection notes, so nobody is left out of the data flow.', 'Data and security'],
        ['Does it work for fees that are not based on sales?', 'The fee engine handles flat monthly, per-user, per-location and population-based fees with CPI escalators, as well as percent of gross. Where a fee is not tied to sales there is no reported sales figure to check against the bank, so reconciliation works differently.', 'Scope and tiers'],
        ['How is the brand or advertising fund handled?', 'As its own sub-ledger, with alerts if fund money is commingled with operating cash, admin-cap tracking, unspent-balance and commitment views, and an annual statement ready for audit. Whether the fund is audited or published is the brand\'s governance decision; FinanceOS makes it audit-ready and continuous.', 'Scope and tiers'],
        ['Does it replace our accountant or finance team?', 'No. Judgement-heavy adjustments stay with your finance team. The output reduces repetitive joins and manual steps rather than removing the accountant.', 'General'],
        ['Can the AI post or send anything on its own?', 'No. The AI does the repetitive work, shows its sources and asks for approval before anything is sent or posted.', 'Money and licences'],
        ['How much history is loaded?', 'A back-fill of 24 to 36 months, which sets baselines for seasonality, peer comparison and anomaly detection.', 'Scope and tiers'],
        ['Does it match everything QuickBooks does?', 'At 100 locations or fewer, each QuickBooks feature from the plan comparison is mapped to an equivalent, listed on that page. Business checking, lending and credit-card products are not replicated; they are partner referrals only.', 'Scope and tiers'],
        ['Which systems does it connect to?', 'Connectors are built per client need across accounting and ERP, CRM, field service, payroll, banking and payments, marketing and BI tools. The integrations page shows the honest status of each, and does not claim every system is already live.', 'Data and security'],
        ['Who sets the accounting policy?', 'You do, with your CPA and auditor. Revenue recognition, allowances and fund accounting are configured with them, and your auditor is included in design reviews.', 'Tax and accounting'],
        ['How long does implementation take?', 'It is delivered in phases rather than as a fixed price or duration. Timelines depend on how many source systems and how much contract interpretation are involved, and we confirm them on the first call.', 'Scope and tiers'],
    ];
}

/** Split a paragraph into its sentences (for bullets). Keeps abbreviations like "e.g." together well enough for the short copy used here. */
function weam_sentences(string $text): array {
    $parts = preg_split('/(?<=[.!?])\s+(?=[A-Z$0-9])/', trim($text)) ?: [];
    return array_values(array_filter(array_map('trim', $parts), fn($p) => $p !== ''));
}

/** Command cards: published weam_module posts in menu order, else the defaults. Each card: title, mods, kpi, points[], url, slug. */
function weam_command_cards(): array {
    $posts = weam_content_posts('weam_module');
    if (!$posts) {
        return array_map(fn($c) => $c + ['url' => '', 'slug' => sanitize_title($c['title'])], weam_default_command_cards());
    }
    return array_map(function (WP_Post $p) {
        $points = preg_split('/\R/', (string) get_post_meta($p->ID, '_weam_points', true), -1, PREG_SPLIT_NO_EMPTY) ?: [];
        return ['title' => get_the_title($p), 'mods' => (string) get_post_meta($p->ID, '_weam_mods', true), 'kpi' => (string) get_post_meta($p->ID, '_weam_kpi', true),
                'points' => array_map('trim', $points), 'url' => (string) get_post_meta($p->ID, '_weam_url', true), 'slug' => $p->post_name];
    }, $posts);
}

/** FAQ: [question, answer] pairs from published weam_faq posts in menu order, else the defaults. */
function weam_faq(): array {
    $posts = weam_content_posts('weam_faq');
    if (!$posts) {
        return weam_default_faq();
    }
    $cats = [];
    foreach (weam_default_faq() as $d) { $cats[sanitize_title($d[0])] = $d[2] ?? 'General'; }
    return array_map(fn(WP_Post $p) => [get_the_title($p), trim(wp_strip_all_tags($p->post_content)), $cats[$p->post_name] ?? 'General'], $posts);
}

/** @return WP_Post[] published posts of a type in editor order; empty when the type is missing or has no posts. */
function weam_content_posts(string $type): array {
    if (!post_type_exists($type)) {
        return [];
    }
    return get_posts(['post_type' => $type, 'post_status' => 'publish', 'numberposts' => 50, 'orderby' => ['menu_order' => 'ASC', 'ID' => 'ASC'], 'suppress_filters' => true]);
}

/** Create a post for every default card and FAQ entry that does not exist yet. Returns how many were created. */
function weam_seed_content(): int {
    $made = 0;
    $defaults = weam_default_product_pages();
    foreach (weam_default_command_cards() as $i => $c) {
        $slug = sanitize_title($c['title']);
        $found = get_posts(['post_type' => 'weam_module', 'name' => $slug, 'post_status' => 'any', 'numberposts' => 1]);
        if ($found) {
            $id = $found[0]->ID;
        } else {
            $id = wp_insert_post(['post_type' => 'weam_module', 'post_status' => 'publish', 'post_title' => $c['title'], 'post_name' => $slug, 'menu_order' => $i + 1,
                                  'post_excerpt' => (string) ($defaults[$slug]['lede'] ?? '')], true);
            if (is_wp_error($id)) { continue; }
            update_post_meta($id, '_weam_kpi', $c['kpi']);
            update_post_meta($id, '_weam_mods', $c['mods']);
            update_post_meta($id, '_weam_points', implode("\n", $c['points']));
            $made++;
        }
        // product page fields and the card's link: only what is missing is filled in, so an editor's change (even emptying a field) is never overwritten
        foreach (weam_product_meta($defaults[$slug] ?? []) + ['_weam_url' => "/platform/$slug/"] as $key => $value) {
            if (!metadata_exists('post', $id, $key)) { update_post_meta($id, $key, $value); }
        }
    }
    foreach (weam_default_faq() as $i => [$q, $a]) {
        $slug = sanitize_title($q);
        if (get_posts(['post_type' => 'weam_faq', 'name' => $slug, 'post_status' => 'any', 'numberposts' => 1])) { continue; }
        $id = wp_insert_post(['post_type' => 'weam_faq', 'post_status' => 'publish', 'post_title' => $q, 'post_name' => $slug, 'post_content' => $a, 'menu_order' => $i + 1], true);
        if (!is_wp_error($id)) { $made++; }
    }
    return $made;
}
