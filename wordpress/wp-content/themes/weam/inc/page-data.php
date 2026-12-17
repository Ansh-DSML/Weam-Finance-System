<?php
/**
 * FILE: wordpress/wp-content/themes/weam/inc/page-data.php
 * DOES: The words for the inner pages (Task 9.1) and the site menus (Task 9.2), in one place an editor or a lawyer can find.
 * HOLDS: weam_page_data($slug) (search title, description, headline, intro, a 40-60 word answer-first paragraph and text blocks per page), weam_render_blocks(), weam_contact(),
 *       weam_menu_items() / weam_render_menu() / weam_render_nav() (primary and footer menus: an editor-built WordPress menu wins, otherwise the defaults here; the header nav adds a "+" and a peek card),
 *       and the filter that hands these defaults to the SEO class in the plugin. Text here is a default: a page whose editor content is not empty shows
 *       the editor's text instead, so legal can replace the privacy and terms wording without a code change.
 */
defined('ABSPATH') || exit;

/**
 * Text for a page, by slug. Rules for anything written here: no number, certificate, customer, logo or "live" claim that is not verified
 * (docs/CLAIMS_REGISTER.md rows 28-31), no duration or price we have not agreed, and plain words.
 * @return array{seo_title?:string,seo_desc?:string,h1?:string,lede?:string,answer?:string,blocks?:array<int,array<string,mixed>>,cta?:bool,updated?:string}
 */
function weam_page_data(string $slug): array {
    $d = [
        'home' => [
            'seo_title' => 'weam|FinanceOS: stop losing royalty you never see',
            'seo_desc'  => 'A finance service for franchise and multi-location brands. We match each location to its bank deposits, find royalty gaps and hand each one to an owner.',
        ],
        'platform' => [
            'answer'    => 'weam|FinanceOS offers finance services for brands that run many locations. Three lead: royalty gap recovery, churn prediction and revenue forecasting. Behind them sit books and payables, a network radar, unbilled work and job margin, the brand fund, and an AI finance assistant. Each sends every exception to a named owner, and people approve.',
            'seo_title' => 'Six finance services for franchise brands | weam|FinanceOS',
            'seo_desc'  => 'Six finance services: royalties, books and payables, network radar, unbilled work, the brand fund and an AI finance assistant. Each has a demo on example data.',
            'h1'        => 'Six finance services. One team.',
            'lede'      => 'Open any service to see it work on example data. Each one finds what the others would miss.',
        ],
        'solutions' => [
            'answer'    => 'Up to 100 locations, weam|FinanceOS can be your whole finance system: ledger, payables, invoicing and the royalty engine in one place. Over 100 locations, we sit on top of the systems you already run, read from them without writing back, and find the royalty shortfalls and deposit gaps they miss. Pick the plan that matches your size.',
            'seo_title' => 'Two plans: up to 100 locations, or over 100 | weam|FinanceOS',
            'seo_desc'  => 'Up to 100 locations we can be your whole finance system. Over 100 we sit on top of the systems you run and find what they miss. Pick your plan.',
            'h1'        => 'Two plans. Pick your size.',
            'lede'      => 'The choice only changes where we start, not what we can do.',
            'blocks'    => [
                ['type' => 'h2', 'text' => 'What both plans share'],
                ['type' => 'p', 'text' => 'Both start from the same rule: we draft and flag, people approve. The services on the [services page](/platform/) work the same way at either size, and the [integrations page](/integrations/) shows which systems we connect to.'],
            ],
        ],
        'up-to-100-locations' => [
            'seo_title' => 'Franchise finance system for up to 100 locations | weam|FinanceOS',
            'seo_desc'  => 'One finance system for franchises up to 100 locations: ledger, payables, invoicing and royalty checks. See what a stack of tools costs, then start with a pilot.',
            'h1'        => 'One finance system for up to 100 locations',
            'lede'      => 'Start with one system early and the pile of subscriptions never forms.',
            'answer'    => 'At 100 locations or fewer, weam|FinanceOS can be your whole finance system: a general ledger with everything QuickBooks offers, plus royalty, brand fund and risk checks. Set it up early and you skip the stack of separate subscriptions most growing networks end up paying for. We begin with a pilot on three to five locations.',
            'slot'      => 'plan-small-scene.jpg',
            'slot_alt'  => 'A franchise operator reviewing one finance system on demo data',
            'pain_h'    => 'Your finance stack bills you again for every location',
            'pain_lead' => 'A ledger here, bill pay there, a royalty sheet, a reporting tool. Each one prices by location or by entity, so the bill climbs with every opening. Move the slider to see yours.',
            'pain'      => [
                'A tool for each job, and each one prices by location or entity.',
                'Royalty is worked out by hand from reports nobody has checked.',
                'The books, the fund and the bank each tell a different story.',
                'Jobs get done and never invoiced until the quarter ends.',
            ],
            'gets_h'    => 'One system from the start, so the pile never forms',
            'gets_lead' => 'Every tool you add is another place where two numbers can disagree. Count the pairs, then fold them into one set of books.',
            'gets'      => [
                ['One set of books', 'A multi-entity ledger with intercompany eliminations and the reports a franchisor needs.'],
                ['Royalty that checks itself', 'Agreement rules as code. Missed revenue and shortfalls go to a named owner.'],
                ['A brand fund kept apart', 'A segregated fund sub-ledger with cap alerts and an audit trail.'],
            ],
            'result_h'  => 'Open the next location without adding a tool',
            'result_lead' => 'Built early, the system grows with the network. This is what changes.',
            'steps_h'   => 'How it starts',
            'steps'     => [
                ['Pilot', 'Three to five locations, read-only, with a real variance report at the end.'],
                ['Move over', 'Bring the books across at your pace. Nothing is switched off until you say so.'],
                ['Run', 'We draft and flag, your team approves, and every change is logged.'],
            ],
            'includes_h' => 'What is included',
            'includes'  => [
                'General ledger and multi-entity books',
                'Bills, approvals and payment runs, with payments through licensed partners',
                'Invoicing and unbilled-work detection',
                'Royalty, brand fund and tech fee engine',
                'Franchisee reporting and peer benchmarks',
                'Tax readiness with CPA review',
                'An AI assistant that answers with cited transactions',
            ],
            'faq'       => [
                ['Do we have to move off QuickBooks on day one?', 'No. You can start on top of your current tools with a pilot and move the books across at your own pace. Replacing a system of record has audit and tax implications, so it is always your decision.'],
                ['Does this replace our CPA?', 'No. Accounting policy is configured with your CPA and auditor, and tax work is prepared for their review.'],
                ['What does a pilot on three to five locations show?', 'A real variance report: what each location reported against what your systems recorded and what reached the bank, with every gap listed and owned.'],
                ['How do payments work?', 'Payments, ACH and banking run through licensed partners. We orchestrate and reconcile them and show their status. We are not the licensed party.'],
                ['How is the stack bill worked out?', 'It multiplies your location count by an example price per location for six kinds of tool, then by twelve months. The prices are assumptions we chose, not quotes. Change any line to match your own invoices.'],
            ],
            'close_h'   => 'See it on three of your locations.',
            'close'     => 'Start with a pilot, or book a call and we will show you how it fits.',
            'other'     => ['Over 100 locations? See the intelligence-layer plan', '/solutions/over-100-locations/'],
        ],
        'over-100-locations' => [
            'seo_title' => 'Franchise finance visibility for 100+ locations | weam|FinanceOS',
            'seo_desc'  => 'Past 100 locations no team can look closely at every one. We read the systems you keep, check every location against its deposits and flag what needs a person.',
            'h1'        => 'Keep every location in view past 100',
            'lede'      => 'As a network grows, the personal touch goes first. We keep every location in view.',
            'answer'    => 'Above 100 locations, no finance team can look closely at every location each month. weam|FinanceOS sits on top of your ERP, CRM and field-service tools, reads from them without writing back, checks every location against its bank deposits and sends each exception to a named owner. Nothing is replaced.',
            'slot'      => 'plan-large-scene.jpg',
            'slot_alt'  => 'A finance team reviewing consolidated locations on demo data',
            'pain_h'    => 'Past 100 locations, the close look disappears',
            'pain_lead' => 'Your team has a fixed number of hours. Each new location takes a slice, so every location gets a thinner look, until some get none. Set your own numbers.',
            'pain'      => [
                'Each system is right about its own corner and wrong about the whole.',
                'Location reports, job systems and bank deposits never line up in one place.',
                'A migration would cost more and risk more than the gap it closes.',
                'Findings reach finance weeks after the money has gone.',
            ],
            'gets_h'    => 'Every location checked, the exceptions ranked',
            'gets_lead' => 'We read the systems you keep and match every location to its deposits. The gaps rise to the top with an owner and a clock. Nothing underneath changes.',
            'gets'      => [
                ['A layer, not a replacement', 'Read-only connections to the systems you keep. We read and never write back.'],
                ['One view of the network', 'Every location consolidated, matched three ways and ranked by risk.'],
                ['Exceptions with owners', 'Each variance gets a named owner and an escalation clock, so nothing sits unseen.'],
            ],
            'result_h'  => 'Personal attention at network scale',
            'result_lead' => 'People stop sweeping and start deciding. Every location is checked, and the hours go where they matter.',
            'steps_h'   => 'How it starts',
            'steps'     => [
                ['Walkthrough', 'We map how we connect to your stack and your franchise agreement.'],
                ['Connect', 'Read-only links to the systems you choose, after data-access rights are confirmed.'],
                ['Reconcile', 'A three-way match across locations, with the first exceptions routed to owners.'],
            ],
            'includes_h' => 'What is included',
            'includes'  => [
                'Live data collection and connectivity across your tools',
                'Royalty and fee engine on top of your agreement',
                'Advertising and brand fund controls',
                'Franchisee reporting and benchmarking',
                'Health and risk early-warning alerts',
                'Receivables, collections and unbilled work',
                'Controls, audit trail and workflow automation',
            ],
            'faq'       => [
                ['Do we need to migrate anything?', 'No. Your ERP, CRM and field-service tools stay as they are and we read from them. There is no migration to plan.'],
                ['Can you connect to our specific systems?', 'Connectors are built per client need. On the call we confirm what connects, how fresh each feed is and when it can be live. We do not claim every system is live today.'],
                ['Who can see what?', 'Data-access rights vary by brand and agreement. We confirm what each connection may read before we switch it on.'],
                ['How is this different from another reporting tool?', 'We do more than show numbers. We match every location three ways, flag the gaps, assign each one to an owner and follow it to closure.'],
                ['How is the review estimate worked out?', 'Reviewers times review hours times sixty gives the minutes your team has each month. Divide by the minutes a proper look takes and you see how many locations get one. The inputs are yours. The defaults are our assumptions, not measurements.'],
            ],
            'close_h'   => 'See it across your whole network.',
            'close'     => 'Book a call and we will map how we connect to your stack, or start with a pilot.',
            'other'     => ['100 locations or fewer? See the full-system plan', '/solutions/up-to-100-locations/'],
        ],
        'integrations' => [
            'answer'    => 'weam|FinanceOS is built to connect to the accounting, ERP, field-service, payments and franchise systems a multi-location brand already runs. This page lists each connector with its honest status. A connector is marked live only after a real sync has been seen in production; until then it is shown as planned.',
            'seo_title' => 'Integrations: the systems we connect to | weam|FinanceOS',
            'seo_desc'  => 'Which accounting, field-service, payments and franchise systems weam|FinanceOS connects to, and the status of each. Nothing is called live until it is verified.',
            'h1'        => 'Integrations',
            'lede'      => 'The systems weam|FinanceOS is built to connect to, with the honest status of each. A connector is called live only after we have seen it sync for real.',
        ],
        'security' => [
            'answer'    => 'weam|FinanceOS is designed so that software drafts and people approve: nothing is posted or paid automatically, every change is logged, and each figure traces back to its source record. This website collects only what you type into its forms plus anonymous page counts, and weam|FinanceOS holds no third-party security certification yet.',
            'seo_title' => 'Security and audit: approvals, logs, data | weam|FinanceOS',
            'seo_desc'  => 'How weam|FinanceOS is designed so that software drafts and people approve, how every change is logged for your CPA, and what this website does with your data.',
            'h1'        => 'Security and audit',
            'lede'      => 'weam|FinanceOS is built so that software drafts and people decide. This page says how the service is designed to work and what this website does with the details you give us.',
            'cta'       => true,
            'blocks'    => [
                ['type' => 'h2', 'text' => 'Approval flow'],
                ['type' => 'ol', 'items' => [
                    'weam|FinanceOS drafts. Journals, statements and notices are prepared by the system or the AI assistant. Nothing is posted or paid automatically.',
                    'A named person approves. Anything that moves money waits for someone on your team who holds the approval permission.',
                    'Everything is logged. The record shows who drafted, who approved, what changed and when.',
                ]],
                ['type' => 'h2', 'text' => 'Controls'],
                ['type' => 'ul', 'items' => [
                    'Read-only connections when weam|FinanceOS sits on top of your systems: it reads from your ERP, field-service and CRM tools and does not write back to them.',
                    'Every variance becomes an exception with an owner and an escalation clock, so nothing sits unnoticed.',
                    'Your customer data is not used to train models.',
                ]],
                ['type' => 'h2', 'text' => 'What your CPA gets'],
                ['type' => 'p', 'text' => 'Logs cannot be edited after the fact, and each figure traces back to the source record it came from. Your accountant can follow any number from a report to the invoice, deposit or job behind it.'],
                ['type' => 'h2', 'text' => 'What this website does with your data'],
                ['type' => 'ul', 'items' => [
                    'The only things we collect are what you type into the Book a call and Request a pilot forms (the [privacy notice](/privacy/) has the list) and a count of which buttons and pages are used, with no name or email attached and only if you accept.',
                    'Questions typed into the demo assistant are not stored or logged. The assistant only ever uses made-up demo data.',
                    'Our internal services are not reachable from the internet. Every request passes one gateway that limits how fast any one address can send, and the pages that talk to those services are signed.',
                    'Leads are deleted after 24 months and usage counts after 90 days. You can ask us to delete your details sooner.',
                ]],
                ['type' => 'h2', 'text' => 'Certifications'],
                ['type' => 'p', 'text' => 'weam|FinanceOS does not yet hold a third-party security certification or audit report. When it does, this page will name it, with the date and what it covers.'],
            ],
        ],
        'request-a-pilot' => [
            'answer'    => 'A weam|FinanceOS pilot connects three to five of your locations read-only, pulls in their history, matches reported sales, system sales and bank deposits, and ends with a findings report for your CFO. You provide read-only access, your royalty terms and one contact. We confirm the timeline on the first call, never before.',
            'seo_title' => 'Request a pilot: three to five locations | weam|FinanceOS',
            'seo_desc'  => 'Connect three to five of your locations read-only, back-fill their history and get a real variance report you can hand to your CFO.',
            'h1'        => 'Request a pilot',
            'lede'      => 'Three to five locations, read-only, with your real variance report at the end.',
            'blocks'    => [
                ['type' => 'h2', 'text' => 'What is in the pilot'],
                ['type' => 'ul', 'items' => [
                    'Read-only links to three to five of your locations.',
                    'Their history pulled in, so there is something to reconcile.',
                    'A three-way match of reported sales, system sales and bank deposits.',
                    'A findings report you can hand to your CFO.',
                ]],
                ['type' => 'h2', 'text' => 'What we need from you'],
                ['type' => 'ul', 'items' => [
                    'Read-only access to the accounting or ERP system the chosen locations use.',
                    'The royalty and fee terms from your franchise agreement.',
                    'One person on your team who can answer questions and approve what we find.',
                ]],
                ['type' => 'h2', 'text' => 'Timeline and price'],
                ['type' => 'p', 'text' => 'We confirm the timeline with you on the first call, once we know which systems we are connecting to. We do not quote a duration or a price before that.'],
            ],
        ],
        'book-a-call' => [
            'answer'    => 'A weam|FinanceOS call is a conversation about your brand: how many locations you run, which systems you use and how your franchise agreement charges royalties. We show how weam|FinanceOS would connect to that stack using demo data, then recommend a first step, either a pilot or a longer walkthrough. There is no obligation.',
            'seo_title' => 'Book a call: how we fit your stack | weam|FinanceOS',
            'seo_desc'  => 'Talk to the weam|FinanceOS team about your brand, the systems you run and your franchise agreement, and leave with a recommended first step.',
            'h1'        => 'Book a call',
            'lede'      => 'Tell us about your brand and we will confirm the next step.',
            'blocks'    => [
                ['type' => 'h2', 'text' => 'What to expect'],
                ['type' => 'ol', 'items' => [
                    'You tell us how many locations you run, which systems you use and how your franchise agreement charges royalties.',
                    'We show how weam|FinanceOS would connect to that stack, using demo data unless you choose otherwise.',
                    'You leave with a recommended first step: a pilot, or a longer walkthrough with your finance team.',
                ]],
                ['type' => 'p', 'text' => 'There is no obligation. If weam|FinanceOS is not a fit we will say so.'],
            ],
        ],
        'case-studies' => [
            'seo_title' => 'Case studies | weam|FinanceOS',
            'seo_desc'  => 'Customer stories with real numbers, published only with the customer\'s written permission.',
            'h1'        => 'Case studies',
            'lede'      => 'Customer stories with real numbers, published only with the customer\'s written permission.',
        ],
        'about' => [
            'answer'    => 'weam|FinanceOS is a finance service for franchisors and multi-location operators. It gives a live view of what each location reported, what the system recorded and what reached the bank, and turns the differences into tasks for the people who own them. With 100 locations or fewer it can be the whole finance system.',
            'seo_title' => 'About and contact | weam|FinanceOS',
            'seo_desc'  => 'weam|FinanceOS is a finance service for brands that run many locations. Who it is for, how we work and how to reach us.',
            'h1'        => 'About and contact',
            'lede'      => 'weam|FinanceOS is a finance service for brands that run many locations.',
            'cta'       => true,
            'blocks'    => [
                ['type' => 'h2', 'text' => 'What we do'],
                ['type' => 'p', 'text' => 'A live view of the money across every location: what each one reported, what the system recorded and what reached the bank, with the differences turned into tasks for the people who own them.'],
                ['type' => 'h2', 'text' => 'Who it is for'],
                ['type' => 'p', 'text' => 'Franchisors and multi-location operators. With 100 locations or fewer weam|FinanceOS can be the whole finance system. Above that it sits on top of the systems you already run.'],
                ['type' => 'h2', 'text' => 'How we work'],
                ['type' => 'ul', 'items' => [
                    'We show a demo on made-up data and say so, rather than a customer result we cannot back.',
                    'We name a connector as live only after we have seen it sync for real. The [integrations page](/integrations/) shows the status of each.',
                    'The software drafts and flags. People approve. [Security and audit](/security/) explains how.',
                    'Customer stories on the [case studies](/case-studies/) page appear only with the customer\'s written permission.',
                ]],
            ],
        ],
        'privacy' => [
            'seo_title' => 'Privacy notice | weam|FinanceOS',
            'seo_desc'  => 'What this website collects when you use it or send a form, why, how long we keep it, who handles it for us and how to ask us to delete it.',
            'h1'        => 'Privacy notice',
            'lede'      => 'What this website collects, why, how long we keep it and how to ask us to delete it.',
            'updated'   => '2026-12-12',
            'blocks'    => [
                ['type' => 'h2', 'text' => 'What we collect'],
                ['type' => 'p', 'text' => 'When you send the Book a call or Request a pilot form we receive what you type: your name, work email, company, number of locations, the tools you use, an optional message and your confirmation that we may contact you. We also record the page you were on and, if you arrived from a campaign link, its campaign tags.'],
                ['type' => 'p', 'text' => 'If you accept usage counts, we count which pages are opened and which buttons are used. Each count carries a random code that lives in your browser tab until you close it. It is not linked to your name or email. If you decline, or your browser sends a Global Privacy Control signal, we count nothing and store nothing.'],
                ['type' => 'p', 'text' => 'Before you choose, we store nothing. After you choose, we save a small cookie named weam_consent for 180 days so we do not ask again. You can change your mind at any time with the Privacy choices button at the bottom of every page. If we use a third-party analytics service, it is loaded only after you accept.'],
                ['type' => 'p', 'text' => 'Questions typed into the demo assistant and numbers typed into the calculator and sandbox are used to give you the answer. We do not store the assistant\'s questions, and the assistant never sees your real data.'],
                ['type' => 'h2', 'text' => 'Why we use it'],
                ['type' => 'p', 'text' => 'To reply to your request, to send you one confirmation email, to route your request to the right person and to understand which parts of the site help visitors. We do not sell your details.'],
                ['type' => 'h2', 'text' => 'How long we keep it'],
                ['type' => 'ul', 'items' => [
                    'Form requests: 24 months, then they are deleted.',
                    'Page and button counts: 90 days, then they are deleted.',
                ]],
                ['type' => 'h2', 'text' => 'Who handles it for us'],
                ['type' => 'p', 'text' => 'These kinds of companies handle your details only to provide their service to us. Each one is named on this page when it is switched on.'],
                ['type' => 'ul', 'items' => [
                    'Website hosting: stores the pages and the form requests.',
                    'Email delivery: sends you the confirmation and sends our team your request.',
                    'Customer records and team chat: receive your request so a person can follow up. Used only where we have set them up.',
                    'Usage analytics: a third-party service is used only if we set one up, and it loads only after you accept usage counts.',
                    'AI provider: used only if the demo assistant\'s language-model option is switched on. It receives the question you typed and made-up demo data, never your name, email or form details.',
                ]],
                ['type' => 'h2', 'text' => 'Using this site'],
                ['type' => 'p', 'text' => 'The [terms of use](/terms/) say what the demos on this site are and are not.'],
                ['type' => 'h2', 'text' => 'Your choices'],
                ['type' => 'p', 'text' => 'You can ask us what we hold about you, ask us to correct it or ask us to delete it. Tell us through the [contact details](/about/) and give the email address you used on the form.'],
            ],
        ],
        'terms' => [
            'seo_title' => 'Terms of use | weam|FinanceOS',
            'seo_desc'  => 'The terms for using the weam|FinanceOS website: demo data is illustrative, what you may and may not do, and where responsibility lies.',
            'h1'        => 'Terms of use',
            'lede'      => 'The terms for using this website.',
            'updated'   => '2026-12-12',
            'blocks'    => [
                ['type' => 'h2', 'text' => 'Demo data'],
                ['type' => 'p', 'text' => 'The calculator, the sandbox, the assistant and the example figures on this site use made-up or assumed numbers. They show how weam|FinanceOS works. They are not a customer result, a quote or financial advice.'],
                ['type' => 'h2', 'text' => 'Using the site'],
                ['type' => 'ul', 'items' => [
                    'Use the site and its demos for your own evaluation of weam|FinanceOS.',
                    'Do not try to overload, probe or break into the site or the services behind it.',
                    'Do not enter another person\'s details in a form.',
                ]],
                ['type' => 'h2', 'text' => 'Names and logos'],
                ['type' => 'p', 'text' => 'Product names and logos of other companies belong to their owners. weam|FinanceOS is not affiliated with or endorsed by them unless it says so.'],
                ['type' => 'h2', 'text' => 'Responsibility'],
                ['type' => 'p', 'text' => 'We work to keep this site accurate and available but give it as it is. A written agreement, not this page, governs any paid use of weam|FinanceOS. How we handle your details is in the [privacy notice](/privacy/).'],
            ],
        ],
    ];
    return $d[$slug] ?? [];
}

/** Escape text, then turn [label](a site path) into a link to that page of this site. Only plain site paths qualify, so nothing else can become a link. */
function weam_inline(string $text): string {
    return (string) preg_replace_callback('~\[([^\]]{1,80})\]\((/[a-z0-9/\-]{0,80})\)~i', static fn (array $m): string => '<a href="' . esc_url(home_url($m[2])) . '">' . $m[1] . '</a>', esc_html($text));
}

/** Print blocks from weam_page_data() as prose. Everything is escaped; headings get an id so they can be linked to. */
function weam_render_blocks(array $blocks): void {
    foreach ($blocks as $b) {
        $type = (string) ($b['type'] ?? '');
        if ($type === 'h2') {
            printf('<h2 id="%s">%s</h2>', esc_attr(sanitize_title((string) $b['text'])), esc_html((string) $b['text']));
        } elseif ($type === 'p') {
            echo '<p>' . weam_inline((string) $b['text']) . '</p>';
        } elseif ($type === 'ul' || $type === 'ol') {
            echo "<$type>";
            foreach ((array) $b['items'] as $item) { echo '<li>' . weam_inline((string) $item) . '</li>'; }
            echo "</$type>";
        } elseif ($type === 'table') {
            echo '<div class="scroll" tabindex="0" role="region" aria-label="' . esc_attr((string) $b['caption']) . '"><table class="compare"><caption class="sr-only">' . esc_html((string) $b['caption']) . '</caption><thead><tr>';
            foreach ((array) $b['head'] as $i => $h) { printf('<th scope="col">%s</th>', $i === 0 ? '<span class="sr-only">Topic</span>' : esc_html((string) $h)); }
            echo '</tr></thead><tbody>';
            foreach ((array) $b['rows'] as $row) {
                echo '<tr>';
                foreach ((array) $row as $i => $cell) { printf($i === 0 ? '<th scope="row">%s</th>' : '<td>%s</td>', esc_html((string) $cell)); }
                echo '</tr>';
            }
            echo '</tbody></table></div>';
        }
    }
}

/** Contact details from Settings > Weam (or WEAM_CONTACT_EMAIL / WEAM_POSTAL_ADDRESS). Empty until someone fills them in: nothing is invented. */
function weam_contact(): array {
    $get = static fn (string $k): string => class_exists('Weam_Settings') ? trim((string) Weam_Settings::get($k)) : '';
    $email = sanitize_email($get('contact_email'));
    return ['email' => is_email($email) ? $email : '', 'address' => $get('postal_address')];
}

/**
 * The links of a menu: [[label, url], ...]. A menu an editor has built in Appearance > Menus and assigned to the location wins; otherwise the defaults.
 * @return array<int,array{0:string,1:string}>
 */
function weam_menu_items(string $location): array {
    static $memo = [];                                       // the header prints the primary menu twice (bar and phone menu): ask the database once per request
    if (isset($memo[$location])) { return $memo[$location]; }
    return $memo[$location] = weam_menu_items_uncached($location);
}

/** @return array<int,array{0:string,1:string}> */
function weam_menu_items_uncached(string $location): array {
    $locations = get_nav_menu_locations();
    if (!empty($locations[$location])) {
        $items = wp_get_nav_menu_items((int) $locations[$location]);
        if (is_array($items) && $items) {
            return array_values(array_map(static fn ($i): array => [wp_strip_all_tags((string) $i->title), (string) $i->url], array_filter($items, static fn ($i): bool => (int) $i->menu_item_parent === 0)));
        }
    }
    $defaults = [
        'primary' => [['Up to 100 locations', '/solutions/up-to-100-locations/'], ['Over 100 locations', '/solutions/over-100-locations/'], ['Services', '/platform/'], ['Integrations', '/integrations/'], ['Security', '/security/']],
        'footer'  => [['Security and audit', '/security/'], ['Case studies', '/case-studies/'], ['About and contact', '/about/'], ['Privacy', '/privacy/'], ['Terms', '/terms/']],
    ];
    return array_map(static fn (array $i): array => [$i[0], home_url($i[1])], $defaults[$location] ?? []);
}

/** Print a menu as plain links (the nav styles in base.css expect links, not a list); $between goes between two links. */
function weam_render_menu(string $location, string $between = ''): void {
    $here  = untrailingslashit((string) strtok((string) ($_SERVER['REQUEST_URI'] ?? '/'), '?'));
    $links = array_map(static fn (array $i): string => sprintf('<a href="%s"%s>%s</a>', esc_url($i[1]), $here !== '' && untrailingslashit((string) wp_parse_url($i[1], PHP_URL_PATH)) === $here ? ' aria-current="page"' : '', esc_html($i[0])), weam_menu_items($location));
    echo implode($between, $links);
}

/**
 * The header nav: the same links as weam_render_menu(), each followed by a "+" mark and a small peek card that says in one sentence what is behind the link (the sentence is the one the Sections
 * navigator already shows, matched by path). A link with no sentence (an item an editor added) stays a plain link. The card is for a pointer only, so it is hidden from screen readers: the link says the same.
 */
function weam_render_nav(string $location): void {
    $here = untrailingslashit((string) strtok((string) ($_SERVER['REQUEST_URI'] ?? '/'), '?'));
    $peek = [];
    foreach (function_exists('weam_sections') ? weam_sections() : [] as $s) { $peek[untrailingslashit((string) $s[1])] = (string) $s[2]; }
    foreach (weam_menu_items($location) as $i) {
        $path = untrailingslashit((string) wp_parse_url($i[1], PHP_URL_PATH));
        $a    = sprintf('<a href="%s"%s>%s</a>', esc_url($i[1]), $here !== '' && $path === $here ? ' aria-current="page"' : '', esc_html($i[0]));
        echo $path !== '' && isset($peek[$path])
            ? '<span class="nav__item">' . $a . '<span class="nav__plus" aria-hidden="true"></span><span class="nav__peek" aria-hidden="true">' . esc_html($peek[$path]) . '</span></span>'
            : $a;
    }
}

add_action('after_setup_theme', static function (): void {
    register_nav_menus(['primary' => 'Primary menu (header)', 'footer' => 'Footer menu']);
});

/** A search-result description from a longer text: whole sentences while they fit in $max characters, else cut at a word. Search engines cut at about 160. */
function weam_snippet(string $text, int $max = 160): string {
    $text = trim((string) preg_replace('/\s+/', ' ', wp_strip_all_tags($text)));
    if (mb_strlen($text) <= $max) { return $text; }
    $out = '';
    foreach (preg_split('/(?<=[.!?])\s+/', $text) ?: [] as $sentence) {
        if (mb_strlen(trim($out . ' ' . $sentence)) > $max) { break; }
        $out = trim($out . ' ' . $sentence);
    }
    if ($out !== '' && mb_strlen($out) >= 70) { return $out; }
    $cut = mb_substr($text, 0, $max - 1);
    $space = mb_strrpos($cut, ' ');
    return rtrim($space !== false ? mb_substr($cut, 0, $space) : $cut, " ,;:-") . '.';
}

/** Give the SEO class in the plugin the defaults above. Cards and connectors derive theirs from their own fields. */
add_filter('weam_seo_defaults', static function (array $defaults, $post): array {
    if ($defaults) { return $defaults; }
    if (is_post_type_archive('weam_case_study')) { $d = weam_page_data('case-studies'); }
    elseif ($post instanceof WP_Post && $post->post_type === 'page') { $d = weam_page_data($post->post_name); }
    elseif ($post instanceof WP_Post && $post->post_type === 'weam_module') {
        $lede = trim((string) (weam_product_page($post)['lede'] ?? ''));
        return ['title' => $post->post_title . ': what it does, with a demo | weam|FinanceOS', 'desc' => weam_snippet($lede !== '' ? $lede : (string) $post->post_excerpt)];
    } elseif ($post instanceof WP_Post && $post->post_type === 'weam_integration') {
        return ['title' => $post->post_title . ' integration: what syncs and when it was verified | weam|FinanceOS',
                'desc'  => 'What weam|FinanceOS syncs with ' . $post->post_title . ', how long setup takes and the date we last saw the connection work for real.'];
    } elseif ($post instanceof WP_Post && $post->post_type === 'weam_case_study') {
        return ['title' => $post->post_title . ': a case study | weam|FinanceOS', 'desc' => weam_snippet((string) $post->post_excerpt)];
    } else { return []; }
    return $d ? ['title' => (string) ($d['seo_title'] ?? ''), 'desc' => (string) ($d['seo_desc'] ?? '')] : [];
}, 10, 2);
