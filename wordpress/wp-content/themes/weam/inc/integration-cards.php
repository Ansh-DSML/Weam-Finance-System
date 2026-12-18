<?php
/**
 * FILE: wordpress/wp-content/themes/weam/inc/integration-cards.php
 * DOES: The words of the /integrations/ page that sit above the full connector list: one sentence per category about what weam|FinanceOS does with that kind of tool, and for two tools in each category a short
 *       description and three plain lines on what the connector is built to do. Nothing else about a connector lives here: the name, logo, category and status always come from the catalogue.
 * HOLDS: weam_integration_cards() (category key => lead and cards by connector slug), weam_integration_monogram() (the letters on a card whose logo file does not exist yet). The lines are what we are built to
 *       read, described the same way for every connector and never as a claim that it works today: the badge on each card shows the catalogue's own status ("On request" until a sync has been seen for real), and
 *       docs/CLAIMS_REGISTER.md row 50 records that these lines describe intended behaviour. No figure, no price, no vendor claim.
 */
defined('ABSPATH') || exit;

/**
 * @return array<string,array{lead:string,cards:array<string,array{0:string,1:list<string>}>}> category key => ['lead' => sentence, 'cards' => slug => [description, three lines]]
 */
function weam_integration_cards(): array {
    return [
        'accounting_erp' => [
            'lead'  => 'The books. We read the ledger, the invoices and the bills, and match every deposit to them.',
            'cards' => [
                'quickbooks-online' => ['Books and ledger for many single-brand and small franchise operators.', ['Reads the chart of accounts, invoices and bills', 'Matches deposits to the entries behind them', 'Drafts journal entries for a person to approve']],
                'netsuite'          => ['An ERP for larger networks and franchisors with many entities.', ['Reads entities, subsidiaries and the general ledger', 'Brings every location into one view', 'Sends each exception to the owner of that entity']],
            ],
        ],
        'field_service' => [
            'lead'  => 'The jobs. We read completed work and invoices, so unbilled jobs show up before the month closes.',
            'cards' => [
                'servicetitan' => ['Jobs and dispatch for home-service brands.', ['Reads completed jobs and invoices by location', 'Flags work that was done but not billed', 'Matches job revenue to the deposit']],
                'jobber'       => ['Quotes, scheduling and invoicing for smaller service teams.', ['Reads quotes, jobs and invoices', 'Flags visits that were never invoiced', 'Compares billed work to money received']],
            ],
        ],
        'franchise_crm' => [
            'lead'  => 'The network. We read the list of locations, owners and agreements that the royalty rules depend on.',
            'cards' => [
                'franconnect' => ['Franchise management: locations, agreements and reported sales.', ['Reads locations, owners and royalty terms', 'Checks reported sales against the books', 'Keeps the list of locations in step']],
                'salesforce'  => ['A CRM where franchise sales and onboarding often live.', ['Reads accounts, locations and agreement dates', 'Links each location to its finance record', 'Sends exceptions back to the account owner']],
            ],
        ],
        'payroll' => [
            'lead'  => 'The people costs. We read pay runs and hours by location, so payroll lines up with sales.',
            'cards' => [
                'adp'   => ['Payroll and HR for employers with many locations.', ['Reads pay runs and hours by location', 'Lines payroll up with sales for each location', 'Flags labour that does not match volume']],
                'gusto' => ['Payroll for smaller operators.', ['Reads pay runs and contractor payments', 'Splits the cost by location', 'Flags payroll that does not match the books']],
            ],
        ],
        'payments_banking' => [
            'lead'  => 'The money in. We read card payouts and bank deposits, the other side of every match.',
            'cards' => [
                'stripe'     => ['Card payments and payouts.', ['Reads charges, fees and payouts', 'Matches each payout to the sales behind it', 'Flags refunds and disputes by location']],
                'bank-feeds' => ['The deposits your bank actually received.', ['Reads transactions from your bank accounts', 'Matches deposits to reported sales', 'Shows what has not landed yet']],
            ],
        ],
        'bi_data' => [
            'lead'  => 'The reports. Matched figures go out to the tools your team already reports in.',
            'cards' => [
                'power-bi'  => ['Reporting your team may already use.', ['Sends matched figures to your reports', 'Keeps location names the same everywhere', 'Refreshes when the match does']],
                'snowflake' => ['A warehouse for teams that keep their data in one place.', ['Sends matched results to tables you choose', 'Keeps history so you can compare months', 'Leaves the rest of your data untouched']],
            ],
        ],
        'comms_docs' => [
            'lead'  => 'The follow-up. Exceptions and approvals reach people where they already work.',
            'cards' => [
                'slack'    => ['Where your team already talks.', ['Posts each exception to its owner', 'Links back to the record', 'Waits for a person to approve']],
                'docusign' => ['Signed agreements and amendments.', ['Reads the signed terms a royalty rule depends on', 'Keeps the signed copy next to the match', 'Flags terms that have changed']],
            ],
        ],
        'ads_reviews' => [
            'lead'  => 'The demand. We read ad spend and review activity by location, next to sales.',
            'cards' => [
                'google-ads' => ['Ad spend by location and campaign.', ['Reads spend by location', 'Lines spend up with sales', 'Feeds the brand fund checks']],
                'podium'     => ['Reviews and messages from customers.', ['Reads review counts and ratings by location', 'Sits next to sales for each location', 'Shows where reviews and revenue move apart']],
            ],
        ],
    ];
}

/** Up to two letters for a card whose logo file does not exist yet: the capitals of the first two words ("Sage Intacct" gives SI), or the first two letters of one word ("Stripe" gives St, "ADP" gives AD). */
function weam_integration_monogram(string $name): string {
    $words = preg_split('/[^A-Za-z0-9]+/', trim($name), -1, PREG_SPLIT_NO_EMPTY) ?: [];
    if (count($words) >= 2) {
        return strtoupper($words[0][0] . $words[1][0]);
    }
    $w = $words[0] ?? '?';
    if (strlen($w) < 2) {
        return strtoupper($w);
    }
    return ctype_upper($w) ? substr($w, 0, 2) : strtoupper($w[0]) . strtolower($w[1]);       // an acronym keeps both capitals (ADP gives AD)
}
