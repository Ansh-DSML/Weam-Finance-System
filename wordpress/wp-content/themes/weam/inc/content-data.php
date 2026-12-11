<?php
/**
 * FILE: wordpress/wp-content/themes/weam/inc/content-data.php
 * DOES: Holds the copy and numbers for home-page sections until they are moved into the weam-
 *       core custom post types.
 * HOLDS: Leak strip stats, six command cards, trust pillars and FAQ entries. Every number here
 *       is listed in docs/CLAIMS_REGISTER.md and must be verified before launch.
 */
defined('ABSPATH') || exit;

function weam_leak_stats(): array {
    return [
        ['big' => '$129,600', 'title' => 'a year of unreported royalty', 'note' => 'Illustrative: 120 units x $900K sales x 6% royalty x 2% under-reporting.'],
        ['big' => '3-way', 'title' => 'live match on every unit', 'note' => 'Franchisee report vs job system vs bank and card deposits.'],
        ['big' => 'Same day', 'title' => 'instead of a 30-day close', 'note' => 'Target for event-driven ingestion. Confirm per customer in the pilot.'],
    ];
}

function weam_command_cards(): array {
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
        ['No unnoticed discrepancies', 'Every variance becomes an owned exception with an escalation clock.'],
        ['Human-approved money movement', 'AI drafts journals, statements and notices. Your team holds the approval keys.'],
        ['Audit and CPA ready', 'Immutable logs and traceable lineage. Customer data is not used to train models.'],
    ];
}

function weam_faq(): array {
    return [
        ['Do we have to replace QuickBooks, NetSuite or ServiceTitan?', 'No. Above 100 locations Weam sits on top of the systems you already run. At 100 or fewer it can also be the full finance system.'],
        ['What does a pilot involve?', 'Three to five locations are connected read-only, history is back-filled, and you receive a real variance report. Timeline is confirmed on the call.'],
        ['Who approves money movement?', 'Always your team. Weam drafts and flags; people approve.'],
        ['Where does our data live?', 'Hosting region and retention are set per customer. Details are on the Security page once published.'],
    ];
}
