<?php
/**
 * FILE: wordpress/wp-content/themes/weam/inc/capabilities.php
 * DOES: Loads the capability catalogue (inc/data/capabilities.json, taken from the "Finance Intelligence Capability Catalogue" working draft) and
 *       answers the questions the two tier pages ask of it.
 * HOLDS: weam_cap() (the whole file, read once), weam_tier_meta($tier) (the words and facts for '100-or-fewer' or 'over-100'),
 *       weam_tier_modules($tier) (modules with only the features that tier delivers, plus counts), weam_delivery_label(), weam_tier_faq($tier).
 *       Nothing here is a price or a promise: the pages that print it say so.
 */
defined('ABSPATH') || exit;

/** @return array<string,mixed> */
function weam_cap(): array {
    static $d = null;
    if ($d === null) {
        $raw = (string) @file_get_contents(get_theme_file_path('inc/data/capabilities.json'));
        $d = json_decode($raw, true);
        $d = is_array($d) ? $d : ['modules' => [], 'qb' => [], 'alerts' => [], 'kpis' => [], 'reports' => [], 'connectors' => [], 'limits' => []];
    }
    return $d;
}

/** The two tiers: key => [json key for delivery, page slug, label, facts]. Anything else maps to the first. */
function weam_tier_key(string $tier): string { return $tier === 'over-100' ? 'over-100' : '100-or-fewer'; }

function weam_delivery_label(string $v): string {
    return match ($v) {
        'Native' => 'Native',
        'Overlay' => 'Overlay',
        'Native + Overlay' => 'Native + Overlay',
        default => 'Not in this tier',
    };
}

/**
 * Modules with only the features a tier delivers.
 * @return array{modules:array<int,array<string,mixed>>,total:int,native:int,overlay:int,both:int,modules_n:int,exclusive:array<int,array<string,string>>}
 */
function weam_tier_modules(string $tier): array {
    $tier = weam_tier_key($tier);
    $col = $tier === 'over-100' ? 't2' : 't1';
    $other = $tier === 'over-100' ? 't1' : 't2';
    $out = ['modules' => [], 'total' => 0, 'native' => 0, 'overlay' => 0, 'both' => 0, 'modules_n' => 0, 'exclusive' => []];
    foreach ((array) (weam_cap()['modules'] ?? []) as $m) {
        $fs = [];
        foreach ($m['features'] as $f) {
            if (($f[$col] ?? '—') === '—') { continue; }
            $f['delivery'] = $f[$col];
            if ($f[$other] === '—') { $out['exclusive'][] = ['id' => $f['id'], 'name' => $f['name']]; }
            $fs[] = $f;
            $out['total']++;
            if ($f['delivery'] === 'Native') { $out['native']++; }
            elseif ($f['delivery'] === 'Overlay') { $out['overlay']++; }
            else { $out['both']++; }
        }
        $m['features'] = $fs;
        $m['note'] = (string) ($m['tier_note'][$col] ?? '');
        if ($fs) { $out['modules'][] = $m; }
    }
    $out['modules_n'] = count($out['modules']);
    return $out;
}

/** Words and facts for a tier page. */
function weam_tier_meta(string $tier): array {
    if (weam_tier_key($tier) === 'over-100') {
        return [
            'key' => 'over-100', 'slug' => 'over-100', 'label' => 'Over 100 locations', 'short' => 'Over 100',
            'eyebrow' => 'Over 100 locations',
            'h1' => 'A finance intelligence layer on top of the systems you already run.',
            'lede' => 'FinanceOS connects, consolidates, reconciles, flags and automates. Your ERP, CRM, field-service and franchise-management platforms stay the systems of record. Nothing is replaced.',
            'seo_title' => 'Over 100 locations: a finance intelligence layer on your systems | FinanceOS by Weam',
            'seo_desc' => 'For networks with more than 100 locations. FinanceOS reads from the systems you already run, reconciles royalties and fees, flags exceptions and automates the follow-up. Nothing is replaced.',
            'who' => 'Larger systems that already run accounting software, ERP, CRM, field-service and franchise-management platforms.',
            'promise' => 'Do not add another financial platform. Make the systems you already have work together.',
            'verb' => 'Overlay',
            'other_url' => '/solutions/100-or-fewer/', 'other_label' => 'See the 100 or fewer path',
        ];
    }
    return [
        'key' => '100-or-fewer', 'slug' => '100-or-fewer', 'label' => '100 locations or fewer', 'short' => '100 or fewer',
        'eyebrow' => '100 locations or fewer',
        'h1' => 'Your entire finance system, with everything QuickBooks offers and more.',
        'lede' => 'For brands that do not need an enterprise ERP and whose finance team is small. The general ledger, payables, invoicing and payroll-to-ledger run on one platform, together with every reconciliation, royalty, fund, risk and automation capability.',
        'seo_title' => '100 locations or fewer: your whole finance system | FinanceOS by Weam',
        'seo_desc' => 'For brands with 100 locations or fewer. The general ledger and everything QuickBooks offers, plus royalty reconciliation, brand fund accounting, risk monitoring and AI automation, on one platform.',
        'who' => 'Brands and multi-location groups that do not need an enterprise ERP and whose finance team is small.',
        'promise' => 'One system instead of a stack of tools. Prefer to keep QuickBooks for now? Start with the overlay path and move the ledger later.',
        'verb' => 'Native',
        'other_url' => '/solutions/over-100/', 'other_label' => 'See the over 100 path',
    ];
}

/** Questions that only belong to one tier. @return array<int,array{0:string,1:string}> */
function weam_tier_faq(string $tier): array {
    if (weam_tier_key($tier) === 'over-100') {
        return [
            ['Does FinanceOS write back into our ERP?', 'FinanceOS reads from your systems. It writes back only where you have approved it, and your ERP stays the system of record.'],
            ['What if our franchise agreement bars connecting outside tools to the core system?', 'Some agreements do, and some collect no financials at all. We map the data-access rights in your agreements first, record which right permits which access, and use only channels the contract allows, such as a franchisor-side feed or an export.'],
            ['How do you handle legacy or closed systems?', 'Through file drops, scheduled exports, SFTP and, where the contract permits, screen-level adapters for platforms such as AS/400-style systems. These are used only through channels your contracts permit.'],
            ['Do you replace our integration platform?', 'No. Tools such as Celigo, MuleSoft, Workato, Zapier, Make, Boomi and Tray.io are used alongside FinanceOS, not replaced.'],
            ['Our franchisees choose their own software. Does that stop this working?', 'Not by itself. Connectors read from the tools franchisees use, and franchisees with no API can send templated spreadsheets, email or SFTP files that are parsed and validated, so nobody is left out of the data flow.'],
            ['Which of the over-100 features are not in the other tier?', 'A small set: for example legacy and closed-system adapters and remote technology-compliance audit support belong to the overlay path only.'],
        ];
    }
    return [
        ['Do we have to move off QuickBooks on day one?', 'No. Supplying the whole accounting system moves audit, tax and liability responsibility onto the platform and your brand, so it needs migration, parallel running and your auditor\'s comfort. An overlay-first path is also offered: keep QuickBooks, add the FinanceOS layer, and migrate the ledger later.'],
        ['Does it really cover everything QuickBooks does?', 'Each QuickBooks feature from the plan comparison is mapped to an equivalent, listed on this page. The exceptions are banking and lending products, which need licensed institutions and are partner referrals only.'],
        ['Can our accountant or auditor get access?', 'Yes. There is no limit on auditor seats, and user permissions use custom roles.'],
        ['Is payroll included?', 'Time entry and payroll-to-ledger reconciliation are included. Payroll processing itself runs through a licensed partner, because FinanceOS is not the licensed party.'],
        ['Who is responsible for tax filing and payments?', 'Payments, ACH movement, tax filing and e-signature use licensed partners or your CPA. FinanceOS orchestrates and reconciles; it is not the licensed party.'],
        ['What if some of our franchisees keep their own tools?', 'Those features are delivered as Native plus Overlay: native for your own workflow, plus connectors for franchisees who keep their own software.'],
    ];
}
