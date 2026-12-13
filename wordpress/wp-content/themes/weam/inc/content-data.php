<?php
/**
 * FILE: wordpress/wp-content/themes/weam/inc/content-data.php
 * DOES: Supplies the copy and numbers for the home-page sections: from wp-admin posts when they exist, from the arrays below otherwise.
 * HOLDS: weam_command_cards(), weam_faq() and weam_faq_groups() (read weam_module / weam_faq posts, fall back to the defaults), the default arrays, the leak stats, the demo three-way match,
 *       the trust pillars, the lead services (weam_lead_services()), the Sections navigator list (weam_sections(), Home first), and weam_seed_content(),
 *       which creates the posts from the defaults and fills in missing product page fields and card links (idempotent: never overwrites an editor's changes).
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

/** The demo three-way match drawn on the home page: one made-up unit. Gap = recorded minus reported; royalty at 6% of the gap. Listed in the claims register as demo data. */
function weam_demo_match(): array {
    return [
        'unit'     => 'Unit 41 (demo data)',
        'reported' => ['label' => 'Franchisee reported', 'value' => 184200, 'pct' => 93.6],
        'recorded' => ['label' => 'Job system recorded', 'value' => 196850, 'pct' => 100],
        'deposits' => ['label' => 'Bank and card deposits', 'value' => 196850, 'pct' => 100],
        'gap'      => 12650,
        'royalty'  => 759,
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

/**
 * The three services that lead the deck, in the owner's order. Each has a one-line promise (`lead`) shown big on its card.
 * The royalty card is the existing module post (it keeps its product page); only its promise is added here. Churn prediction and revenue forecasting do not have posts or product
 * pages yet, so they are written here in full and their cards point to Book a call. "90 days earlier" is a target, listed in docs/CLAIMS_REGISTER.md, not a measured result.
 * @return array<string,array<string,mixed>> slug => card (a module slug carries only its `lead`)
 */
function weam_lead_services(): array {
    return [
        'royalty-and-fee-engine' => ['lead' => 'Spot royalty gaps as they happen, and recover what is owed.'],
        'churn-prediction' => ['title' => 'Churn prediction', 'mods' => 'Operational signals, reviews, sales trend', 'kpi' => '', 'slug' => 'churn-prediction', 'url' => '',
            'lead' => 'Predict churn from operational signals, reviews and sales trend, aiming to catch it 90 days earlier.',
            'points' => ['Operational signals such as sales, royalty and payment behaviour', 'Review and rating trends read next to the numbers', 'A change in sales trend flagged before it turns into a missed payment', 'Every at-risk location gets an owner and a next step']],
        'revenue-forecasting' => ['title' => 'Revenue forecasting', 'mods' => 'Time-series forecasting, scenarios', 'kpi' => '', 'slug' => 'revenue-forecasting', 'url' => '',
            'lead' => 'Time-series forecasting for sharper revenue forecasts, for every location and the whole network.',
            'points' => ['Time-series models trained on each location\'s sales history', 'Seasonality and the ramp-up of new locations built in', 'A forecast for every location, rolled up to the network', 'What-if scenarios for fee changes and openings']],
    ];
}

function weam_trust_pillars(): array {
    return [
        ['No unnoticed discrepancies', 'Every variance becomes an owned exception with an escalation clock.'],
        ['Human-approved money movement', 'AI drafts journals, statements and notices. Your team holds the approval keys.'],
        ['Audit and CPA ready', 'Immutable logs and traceable lineage. Customer data is not used to train models.'],
    ];
}

/**
 * The three steps of how it works, as visitors read them. Each step: [heading, text].
 * @return array<int,array{0:string,1:string}>
 */
function weam_how_steps(): array {
    return [
        ['We connect', 'Read-only links to the accounting, job, CRM and payroll tools you already run. Nothing is replaced and nothing is written back.'],
        ['We match', 'Every location is matched three ways: what the franchisee reported, what the job system recorded and what reached the bank.'],
        ['We assign', 'Each gap becomes an exception with a named owner and an escalation clock, so nothing sits unseen.'],
    ];
}

/** The Sections navigator printed above the footer on every page: [label, path, one line]. Home is always first. */
function weam_sections(): array {
    return [
        ['Home', '/', 'The hook, the two plans and the proof.'],
        ['Services', '/platform/', 'Royalty gaps, churn prediction and revenue forecasting lead the list.'],
        ['Up to 100 locations', '/solutions/up-to-100-locations/', 'We run your whole finance system.'],
        ['Over 100 locations', '/solutions/over-100-locations/', 'A finance layer on top of the systems you keep.'],
        ['Integrations', '/integrations/', 'The tools we connect to, each with its honest status.'],
        ['Security and audit', '/security/', 'Who approves, what is logged, how data is handled.'],
        ['Case studies', '/case-studies/', 'Customer stories, only with written permission.'],
        ['About and contact', '/about/', 'Who we are and how to reach us.'],
    ];
}

/** How many capabilities the catalogue lists, said as a floor on purpose ("300+"): the catalogue is a working draft of what we can build per brand, not a list of live features. */
function weam_catalogue_floor(): int {
    return 300;
}

/**
 * The FAQ in reading order: [question, answer, group]. Answers lead with the direct answer. Where a limit exists (licensed partners, CPA review, data rights, near real time)
 * the answer states it, in the words of the capability catalogue's "Claims, limits and honest positioning" section.
 * @return array<int,array{0:string,1:string,2:string}>
 */
function weam_default_faq(): array {
    $fit = 'Fit and scope'; $cost = 'Cost and timing'; $ctl = 'Money and control'; $sec = 'Data and security'; $con = 'Connections'; $cov = 'What we cover'; $work = 'Working with us';
    return [
        ['What is weam|FinanceOS?', 'weam|FinanceOS is a finance service for franchise and multi-location brands. We connect your systems, match what each location reported to what the system recorded and what reached the bank, and hand every gap to a named owner. Up to 100 locations we can be your whole finance system. Above that we sit on top of your existing systems.', $fit],
        ['Who is it for?', 'Franchisors and multi-location operators who need to keep a network of locations honest. If royalties, brand funds or per-location margins are tracked in spreadsheets, or three systems disagree about last month, it fits. A single location with no royalty or fund to check is not the right size.', $fit],
        ['What changes at 100 locations?', 'Up to 100 locations we can supply the whole finance system: ledger, payables, invoicing and everything QuickBooks offers, plus our royalty, fund and risk checks. Above 100 we add a finance intelligence layer on top of your ERP, CRM and field-service tools and replace nothing. The same checks run either way. Only the starting point differs.', $fit],
        ['Do we have to replace QuickBooks, NetSuite or ServiceTitan?', 'No. Above 100 locations nothing is replaced: your systems stay the system of record and we read from them. At 100 or fewer you can move to our ledger or start as an overlay and decide later. Replacing a system of record has audit, tax and liability implications, so we never push it.', $fit],
        ['Is this software we have to learn?', 'It is a service. Our team sets up the connections, configures the rules with your CPA and watches the exceptions. Your team works from the dashboards and the exception queue and asks questions in plain English.', $fit],

        ['What does it cost?', 'We do not publish a price and we will not quote one before we know your locations, systems and scope. A call gets you a clear answer for your case, and a pilot lets you see the value before you decide anything bigger.', $cost],
        ['What does a pilot involve?', 'Three to five locations are connected read-only, history is back-filled, and you receive a real variance report you can hand to your CFO. We confirm the timeline on the first call, never before.', $cost],
        ['How long until we see results?', 'A pilot is how you find out. We confirm the timeline on the first call, once we know which systems we are connecting to, and we never quote a duration before that.', $cost],
        ['Can we start small?', 'Yes. A pilot on three to five locations is the first step we recommend. It is read-only, so your own systems are untouched while we work.', $cost],

        ['Who approves money movement?', 'Always your team. We draft and flag; people approve. Nothing is posted or paid automatically, and every change is logged with who drafted it, who approved it and when.', $ctl],
        ['Do you move money or file our taxes?', 'No. Payments, ACH, banking, lending, payroll processing, tax filing and e-signature stay with licensed partners. We orchestrate, reconcile and show status, and we are not the licensed party.', $ctl],
        ['Will this lower our tax bill?', 'We do not promise a tax reduction. We provide tax readiness and optimisation: nexus tracking, a CPA-ready vault and workpapers your CPA reviews. The filing and the final call stay with your CPA.', $ctl],
        ['Will you catch every discrepancy?', 'We aim for no unnoticed discrepancies. Every variance becomes an exception with an owner and an escalation clock, so a gap cannot sit unseen. We do not claim a discrepancy can never happen.', $ctl],
        ['How do you handle royalty rules that differ by franchisee?', 'Agreement rules are configured as code: percent of gross, minimums, ramps and escalators. We set them up with your team and your CPA, and every royalty draft shows the rule it used.', $ctl],

        ['Where does our data live?', 'Hosting region and retention are set per customer. The Security and audit page explains how the service and this website handle data.', $sec],
        ['Is our data used to train AI models?', 'No. Customer data is not used to train models.', $sec],
        ['Can you read from our systems without changing them?', 'Yes. When we sit on top of your systems the connections are read-only. We read from your ERP, CRM and field-service tools and do not write back.', $sec],
        ['Do you hold a security certification?', 'Not yet. We do not hold a third-party security certification or audit report today. When we do, the Security and audit page will name it, with the date and what it covers.', $sec],
        ['Who is allowed to see which data?', 'Data-access rights vary by brand and by agreement. We confirm what each connection is allowed to read before we switch it on.', $sec],

        ['Which systems do you connect to?', 'Accounting and ERP, field-service, CRM, payroll, payments and franchise-management tools. The Integrations page lists each connector with its honest status. A connector is marked live only after we have seen a real sync.', $con],
        ['What if our system is not on the list?', 'Connectors are built per client need. Tell us your stack on the call and we confirm what connects and when. We do not claim every system is live today.', $con],
        ['How fresh is the data?', 'Near real time, and the freshness of every feed is shown next to its numbers. We do not claim every system streams instantly.', $con],
        ['Do franchisees have to change their tools?', 'No. Franchisees keep their own tools. We read what their systems already record, and where a report is still manual a franchisee portal collects it.', $con],

        ['What can weam|FinanceOS actually do?', 'Our capability catalogue lists more than ' . weam_catalogue_floor() . ' capabilities across 23 modules. Three services lead: royalty gap recovery, churn prediction and revenue forecasting. Books and payables, a network radar, unbilled work, the brand fund and an AI assistant sit behind them. The rest is built per brand, and the catalogue is a working draft, not live features.', $cov],
        ['Do you handle the brand or ad fund?', 'Yes. A segregated fund sub-ledger with admin-cap alerts, local-marketing minimum checks and ad spend linked to booked revenue, so fund money stays apart from operating money.', $cov],
        ['Can you find work that was done but never invoiced?', 'Yes. We compare completed jobs to invoices and list the ones with no invoice, so unbilled work is chased before it ages.', $cov],
        ['Do you cover payroll, payables and inventory?', 'Yes, as modules in the catalogue: payroll-to-ledger reconciliation, payables with duplicate detection, and inventory at FIFO or average cost. We do not process payroll ourselves. That stays with your payroll provider.', $cov],
        ['Does the AI assistant make decisions?', 'No. It answers plain-English questions with cited transactions and drafts journals, statements and notices. A named person approves anything that moves money.', $cov],
        ['Can you help when we buy or onboard locations?', 'Yes. Acquisition, migration and onboarding is a module in the catalogue: mapping a new location chart of accounts and bringing it onto your reporting. Scope is confirmed per brand.', $cov],

        ['Who will we work with?', 'A senior team with 25 or more years of experience each, covering engineering, design, project management, finance operations and data. A project manager is your single point of contact.', $work],
        ['What do we need to provide?', 'Read-only access to the systems the chosen locations use, the royalty and fee terms from your franchise agreement, and one person who can answer questions and approve what we find.', $work],
        ['What do you not do?', 'We do not give legal, tax or accounting advice, we do not file taxes or move money, and we do not replace your CPA or auditor. Accounting policy is configured with your CPA and auditor.', $work],
    ];
}

/** Old default answers that were replaced: slug => md5 of the old text. An unedited post (same text) is updated or retired; an edited one is never touched. */
function weam_legacy_faq(): array {
    return [
        'what-is-weam' => '7fcf9028a0f2e3a723a1e952266522c1',
        'do-we-have-to-replace-quickbooks-netsuite-or-servicetitan' => 'f83f2a116c0999ca41a0eac8bd9975ab',
        'what-does-a-pilot-involve' => '9a6e6ee2542a9e938ea19963bbfc9c71',
        'who-approves-money-movement' => '7a95567b32f2ef6a75bf4afed3c6dfda',
        'where-does-our-data-live' => 'e52ed2b95a5791c9d7f59d1d54d8feed',
        'what-can-weamfinanceos-actually-do' => '400e12e15cbc62d94e57e6e1809d6bd6',
    ];
}

/** Command cards: published weam_module posts in menu order, else the defaults. Each card: title, mods, kpi, points[], url, slug. */
function weam_command_cards(): array {
    $posts = weam_content_posts('weam_module');
    $modules = $posts ? array_map(static function (WP_Post $p): array {
        $points = preg_split('/\R/', (string) get_post_meta($p->ID, '_weam_points', true), -1, PREG_SPLIT_NO_EMPTY) ?: [];
        return ['title' => get_the_title($p), 'mods' => (string) get_post_meta($p->ID, '_weam_mods', true), 'kpi' => (string) get_post_meta($p->ID, '_weam_kpi', true),
                'points' => array_map(static fn (string $s): string => trim(str_replace('*', '', $s)), $points), 'url' => (string) get_post_meta($p->ID, '_weam_url', true), 'slug' => $p->post_name];
    }, $posts) : array_map(static fn (array $c): array => $c + ['url' => '', 'slug' => sanitize_title($c['title'])], weam_default_command_cards());
    $out = [];
    foreach (weam_lead_services() as $slug => $lead) {                  // the three that lead, in this order
        if (isset($lead['title'])) { $out[] = $lead; continue; }        // written in code (no product page yet)
        foreach ($modules as $i => $m) {
            if ($m['slug'] === $slug) { $out[] = ['lead' => $lead['lead']] + $m; unset($modules[$i]); }
        }
    }
    $lead_count = count($out);
    foreach ($modules as $m) { $out[] = $m; }
    return array_values(array_map(static fn (array $c, int $i): array => $c + ['lead' => '', 'is_lead' => $i < $lead_count], $out, array_keys($out)));
}

/** FAQ: [question, answer, group] from published weam_faq posts in menu order, else the defaults. A post with no group is filed under "More questions". */
function weam_faq(): array {
    $posts = weam_content_posts('weam_faq');
    if (!$posts) {
        return weam_default_faq();
    }
    return array_map(static function (WP_Post $p): array {
        $group = trim((string) get_post_meta($p->ID, '_weam_group', true));
        return [get_the_title($p), trim(wp_strip_all_tags($p->post_content)), $group !== '' ? $group : 'More questions'];
    }, $posts);
}

/** The FAQ as ordered groups: [group name => [[question, answer], ...]]. Groups appear in the order of their first question. */
function weam_faq_groups(?array $faq = null): array {
    $out = [];
    foreach ($faq ?? weam_faq() as $q) {
        $out[$q[2] ?? 'More questions'][] = [$q[0], $q[1]];
    }
    return $out;
}

/** @return WP_Post[] published posts of a type in editor order; empty when the type is missing or has no posts. */
function weam_content_posts(string $type): array {
    if (!post_type_exists($type)) {
        return [];
    }
    return get_posts(['post_type' => $type, 'post_status' => 'publish', 'numberposts' => 100, 'orderby' => ['menu_order' => 'ASC', 'ID' => 'ASC'], 'suppress_filters' => true]);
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
    $legacy = weam_legacy_faq();
    $new_slugs = [];
    foreach (weam_default_faq() as [$q, $a, $group]) { $new_slugs[sanitize_title($q)] = true; }
    foreach ($legacy as $slug => $md5) {                                  // an old default nobody edited: bring it up to date, or retire it when it no longer exists
        $old = get_posts(['post_type' => 'weam_faq', 'name' => $slug, 'post_status' => 'any', 'numberposts' => 1]);
        if (!$old || md5(trim((string) $old[0]->post_content)) !== $md5) { continue; }
        if (empty($new_slugs[$slug])) { wp_trash_post($old[0]->ID); }
    }
    foreach (weam_default_faq() as $i => [$q, $a, $group]) {
        $slug = sanitize_title($q);
        $found = get_posts(['post_type' => 'weam_faq', 'name' => $slug, 'post_status' => 'any', 'numberposts' => 1]);
        if ($found) {
            $post = $found[0];
            if (isset($legacy[$slug]) && md5(trim((string) $post->post_content)) === $legacy[$slug]) {          // unedited old default: new wording
                wp_update_post(['ID' => $post->ID, 'post_content' => $a, 'menu_order' => $i + 1]);
            }
            if (!metadata_exists('post', $post->ID, '_weam_group')) { update_post_meta($post->ID, '_weam_group', $group); }
            continue;
        }
        $id = wp_insert_post(['post_type' => 'weam_faq', 'post_status' => 'publish', 'post_title' => $q, 'post_name' => $slug, 'post_content' => $a, 'menu_order' => $i + 1], true);
        if (!is_wp_error($id)) { update_post_meta($id, '_weam_group', $group); $made++; }
    }
    return $made;
}
