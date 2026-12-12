<?php
/**
 * FILE: wordpress/wp-content/themes/weam/inc/page-data.php
 * DOES: The words for the inner pages (Task 9.1) and the site menus (Task 9.2), in one place an editor or a lawyer can find.
 * HOLDS: weam_page_data($slug) (search title, description, headline, intro, a 40-60 word answer-first paragraph and text blocks per page), weam_render_blocks(), weam_contact(),
 *       weam_menu_items() / weam_render_menu() (primary and footer menus: an editor-built WordPress menu wins, otherwise the defaults here),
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
            'seo_title' => 'FinanceOS by Weam: live financial intelligence for multi-location brands',
            'seo_desc'  => 'FinanceOS compares reported sales, system sales and bank deposits for every location, finds royalty shortfalls and sends each exception to an owner. Try it on demo data.',
        ],
        'platform' => [
            'answer'    => 'The FinanceOS platform is six command cards for brands that run many locations: royalties and fees, books and payables, a network radar, unbilled work and job margin, the brand fund, and an AI finance assistant. Each card finds what the others would miss, shows it on demo data here, and sends every exception to a named owner.',
            'seo_title' => 'Platform: six command cards for franchise finance | FinanceOS by Weam',
            'seo_desc'  => 'The FinanceOS platform is six command cards: royalties, books and payables, network radar, unbilled work, the brand fund and an AI finance assistant. Each has a demo.',
        ],
        'solutions' => [
            'answer'    => 'With 100 locations or fewer, FinanceOS can be your full finance system: ledger, payables, invoicing and the royalty engine in one place. With over 100 locations it sits on top of the systems you already run, reads from them without writing back, and finds the royalty shortfalls and deposit gaps they miss.',
            'seo_title' => 'Solutions by scale: 100 locations or fewer, or over 100 | FinanceOS by Weam',
            'seo_desc'  => 'With 100 locations or fewer FinanceOS can be your full finance system. Above 100 it sits on top of the systems you run and finds what they miss. Compare the two.',
            'h1'        => 'One platform, two ways in',
            'lede'      => 'Pick the size of your network. The choice only changes where FinanceOS starts, not what it can do.',
            'blocks'    => [
                ['type' => 'h2', 'text' => 'The two starting points side by side'],
                ['type' => 'table', 'caption' => 'How FinanceOS starts for a network with 100 locations or fewer, and for one with over 100',
                 'head' => ['', '100 locations or fewer', 'Over 100 locations'],
                 'rows' => [
                    ['Where FinanceOS starts', 'As your full finance system', 'As an intelligence layer on top of your systems'],
                    ['Your accounting or ERP system', 'You move over at your own pace', 'Stays exactly as it is'],
                    ['How it connects', 'Ledger, payables and the royalty engine are built in', 'Read-only connections to your ERP, field-service and CRM tools'],
                    ['First step', 'A pilot on three to five locations', 'A walkthrough of how it connects to your stack and franchise agreement'],
                    ['Who approves money movement', 'Your team', 'Your team'],
                 ]],
                ['type' => 'p', 'text' => 'Both start from the same rule: FinanceOS drafts and flags, people approve. The six command cards on the [platform page](/platform/) work the same way at either size, and the [integrations page](/integrations/) shows which systems FinanceOS connects to.'],
            ],
        ],
        'integrations' => [
            'answer'    => 'FinanceOS is built to connect to the accounting, ERP, field-service, payments and franchise systems a multi-location brand already runs. This page lists each connector with its honest status. A connector is marked live only after a real sync has been seen in production; until then it is shown as planned.',
            'seo_title' => 'Integrations: the systems FinanceOS is built to connect to | FinanceOS by Weam',
            'seo_desc'  => 'Which accounting, field-service, payments and franchise systems FinanceOS is planned to connect to, and the status of each. Nothing is called live until it is verified.',
            'h1'        => 'Integrations',
            'lede'      => 'The systems FinanceOS is built to connect to, with the honest status of each. A connector is called live only after we have seen it sync for real.',
        ],
        'security' => [
            'answer'    => 'FinanceOS is designed so that software drafts and people approve: nothing is posted or paid automatically, every change is logged, and each figure traces back to its source record. This website collects only what you type into its forms plus anonymous page counts, and Weam holds no third-party security certification yet.',
            'seo_title' => 'Security and audit: approvals, audit trail, data handling | FinanceOS by Weam',
            'seo_desc'  => 'How FinanceOS is designed so that software drafts and people approve, how every change is logged for your CPA, and what this website does with your data.',
            'h1'        => 'Security and audit',
            'lede'      => 'FinanceOS is built so that software drafts and people decide. This page says how the product is designed to work and what this website does with the details you give us.',
            'cta'       => true,
            'blocks'    => [
                ['type' => 'h2', 'text' => 'Approval flow'],
                ['type' => 'ol', 'items' => [
                    'FinanceOS drafts. Journals, statements and notices are prepared by the system or the AI assistant. Nothing is posted or paid automatically.',
                    'A named person approves. Anything that moves money waits for someone on your team who holds the approval permission.',
                    'Everything is logged. The record shows who drafted, who approved, what changed and when.',
                ]],
                ['type' => 'h2', 'text' => 'Controls'],
                ['type' => 'ul', 'items' => [
                    'Read-only connections when FinanceOS sits on top of your systems: it reads from your ERP, field-service and CRM tools and does not write back to them.',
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
                ['type' => 'p', 'text' => 'FinanceOS does not yet hold a third-party security certification or audit report. When it does, this page will name it, with the date and what it covers.'],
            ],
        ],
        'request-a-pilot' => [
            'answer'    => 'A FinanceOS pilot connects three to five of your locations read-only, pulls in their history, matches reported sales, system sales and bank deposits, and ends with a findings report for your CFO. You provide read-only access, your royalty terms and one contact. We confirm the timeline on the first call, never before.',
            'seo_title' => 'Request a pilot: three to five locations, read-only | FinanceOS by Weam',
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
            'answer'    => 'A call with Weam is a conversation about your brand: how many locations you run, which systems you use and how your franchise agreement charges royalties. We show how FinanceOS would connect to that stack using demo data, then recommend a first step, either a pilot or a longer walkthrough. There is no obligation.',
            'seo_title' => 'Book a call: how FinanceOS fits your stack and agreement | FinanceOS by Weam',
            'seo_desc'  => 'Talk to the Weam team about your brand, the systems you run and your franchise agreement, and leave with a recommended first step.',
            'h1'        => 'Book a call',
            'lede'      => 'Tell us about your brand and we will confirm the next step.',
            'blocks'    => [
                ['type' => 'h2', 'text' => 'What to expect'],
                ['type' => 'ol', 'items' => [
                    'You tell us how many locations you run, which systems you use and how your franchise agreement charges royalties.',
                    'We show how FinanceOS would connect to that stack, using demo data unless you choose otherwise.',
                    'You leave with a recommended first step: a pilot, or a longer walkthrough with your finance team.',
                ]],
                ['type' => 'p', 'text' => 'There is no obligation. If Weam is not a fit we will say so.'],
            ],
        ],
        'case-studies' => [
            'seo_title' => 'Case studies | FinanceOS by Weam',
            'seo_desc'  => 'Customer stories with real numbers, published only with the customer\'s written permission.',
            'h1'        => 'Case studies',
            'lede'      => 'Customer stories with real numbers, published only with the customer\'s written permission.',
        ],
        'about' => [
            'answer'    => 'Weam builds FinanceOS, finance software for franchisors and multi-location operators. It gives a live view of what each location reported, what the system recorded and what reached the bank, and turns the differences into tasks for the people who own them. With 100 locations or fewer it can be the whole finance system.',
            'seo_title' => 'About and contact | FinanceOS by Weam',
            'seo_desc'  => 'Weam builds FinanceOS, finance software for brands that run many locations. Who it is for, how we work and how to reach us.',
            'h1'        => 'About and contact',
            'lede'      => 'Weam builds FinanceOS, finance software for brands that run many locations.',
            'cta'       => true,
            'blocks'    => [
                ['type' => 'h2', 'text' => 'What we are building'],
                ['type' => 'p', 'text' => 'A live view of the money across every location: what each one reported, what the system recorded and what reached the bank, with the differences turned into tasks for the people who own them.'],
                ['type' => 'h2', 'text' => 'Who it is for'],
                ['type' => 'p', 'text' => 'Franchisors and multi-location operators. With 100 locations or fewer FinanceOS can be the whole finance system. Above that it sits on top of the systems you already run.'],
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
            'seo_title' => 'Privacy notice | FinanceOS by Weam',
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
            'seo_title' => 'Terms of use | FinanceOS by Weam',
            'seo_desc'  => 'The terms for using the weam.ai FinanceOS website: demo data is illustrative, what you may and may not do, and where responsibility lies.',
            'h1'        => 'Terms of use',
            'lede'      => 'The terms for using this website.',
            'updated'   => '2026-12-12',
            'blocks'    => [
                ['type' => 'h2', 'text' => 'Demo data'],
                ['type' => 'p', 'text' => 'The calculator, the sandbox, the assistant and the example figures on this site use made-up or assumed numbers. They show how FinanceOS works. They are not a customer result, a quote or financial advice.'],
                ['type' => 'h2', 'text' => 'Using the site'],
                ['type' => 'ul', 'items' => [
                    'Use the site and its demos for your own evaluation of FinanceOS.',
                    'Do not try to overload, probe or break into the site or the services behind it.',
                    'Do not enter another person\'s details in a form.',
                ]],
                ['type' => 'h2', 'text' => 'Names and logos'],
                ['type' => 'p', 'text' => 'Product names and logos of other companies belong to their owners. Weam is not affiliated with or endorsed by them unless it says so.'],
                ['type' => 'h2', 'text' => 'Responsibility'],
                ['type' => 'p', 'text' => 'We work to keep this site accurate and available but give it as it is. A written agreement, not this page, governs any paid use of FinanceOS. How we handle your details is in the [privacy notice](/privacy/).'],
            ],
        ],
    ];
    foreach (['100-or-fewer', 'over-100'] as $tier) {          // the two tier pages take their words from inc/capabilities.php
        $m = weam_tier_meta($tier);
        $d[$tier] = ['seo_title' => $m['seo_title'], 'seo_desc' => $m['seo_desc'], 'h1' => $m['h1'], 'lede' => $m['lede']];
    }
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
        'primary' => [['Platform', '/platform/'], ['100 or fewer', '/solutions/100-or-fewer/'], ['Over 100', '/solutions/over-100/'], ['Integrations', '/integrations/'], ['Security and audit', '/security/']],
        'footer'  => [['Security and audit', '/security/'], ['Case studies', '/case-studies/'], ['About and contact', '/about/'], ['Privacy', '/privacy/'], ['Terms', '/terms/']],
    ];
    return array_map(static fn (array $i): array => [$i[0], home_url($i[1])], $defaults[$location] ?? []);
}

/** Print a menu as plain links (the nav styles in base.css expect links, not a list); $between goes between two links. */
function weam_render_menu(string $location, string $between = ''): void {
    $links = array_map(static fn (array $i): string => sprintf('<a href="%s">%s</a>', esc_url($i[1]), esc_html($i[0])), weam_menu_items($location));
    echo implode($between, $links);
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
        return ['title' => $post->post_title . ': what it does, with a demo | FinanceOS by Weam', 'desc' => weam_snippet($lede !== '' ? $lede : (string) $post->post_excerpt)];
    } elseif ($post instanceof WP_Post && $post->post_type === 'weam_integration') {
        return ['title' => $post->post_title . ' integration: what syncs and when it was verified | FinanceOS by Weam',
                'desc'  => 'What FinanceOS syncs with ' . $post->post_title . ', how long setup takes and the date we last saw the connection work for real.'];
    } elseif ($post instanceof WP_Post && $post->post_type === 'weam_case_study') {
        return ['title' => $post->post_title . ': a FinanceOS case study | FinanceOS by Weam', 'desc' => weam_snippet((string) $post->post_excerpt)];
    } else { return []; }
    return $d ? ['title' => (string) ($d['seo_title'] ?? ''), 'desc' => (string) ($d['seo_desc'] ?? '')] : [];
}, 10, 2);
