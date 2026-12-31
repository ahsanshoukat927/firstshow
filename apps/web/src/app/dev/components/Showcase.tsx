"use client";

import { type ReactNode, useState } from "react";

import { BottomNav } from "@/components/ui/BottomNav";
import { Button } from "@/components/ui/Button";
import { Card } from "@/components/ui/Card";
import { Chip } from "@/components/ui/Chip";
import { DesktopHeader } from "@/components/ui/DesktopHeader";
import { Input } from "@/components/ui/Input";
import { Notice } from "@/components/ui/Notice";
import { ProgressBar } from "@/components/ui/ProgressBar";
import { StatTile } from "@/components/ui/StatTile";
import { Switch } from "@/components/ui/Switch";
import { Ticket } from "@/components/ui/Ticket";
import { Toast, useToast } from "@/components/ui/Toast";

const languages = ["All", "Urdu", "Hindi", "Punjabi"];
const navHrefs = { discover: "#discover", myFilms: "#my-films", tickets: "#tickets" };

function Section({ name, children }: { name: string; children: ReactNode }) {
  return (
    <section aria-label={name} className="flex flex-col gap-4 px-5">
      <h2 className="font-display text-card-title">{name}</h2>
      <div data-component={name} className="flex flex-wrap items-start gap-4">
        {children}
      </div>
    </section>
  );
}

function SwitchCard(props: { name: string; note: string; on: boolean; disabled?: boolean }) {
  const [on, setOn] = useState(props.on);
  return (
    <Card className="flex w-[374px] max-w-full items-center justify-between gap-4">
      <div>
        <div className="font-semibold">{props.name}</div>
        <div className="text-small text-text-muted">{props.note}</div>
      </div>
      <Switch label={props.name} checked={on} onCheckedChange={setOn} disabled={props.disabled} />
    </Card>
  );
}

function SampleQr() {
  return (
    <svg
      role="img"
      aria-label="Entry QR code"
      className="fill-paper-ink"
      width="140"
      height="140"
      viewBox="0 0 21 21"
      shapeRendering="crispEdges"
    >
      <path d="M0 0h7v7H0zM14 0h7v7h-7zM0 14h7v7H0zM9 1h1v2H9zM11 2h2v1h-2zM9 4h3v1H9zM8 8h2v2H8zM11 8h3v1h-3zM15 9h2v2h-2zM18 8h2v1h-2zM9 11h1v3H9zM12 12h2v2h-2zM16 13h3v1h-3zM8 16h2v1H8zM11 15h1v3h-1zM13 17h3v2h-3zM17 16h1v1h-1zM19 18h2v3h-2zM9 19h2v2H9z" />
      <path className="fill-paper" d="M1 1h5v5H1zM15 1h5v5h-5zM1 15h5v5H1z" />
      <path d="M2 2h3v3H2zM16 2h3v3h-3zM2 16h3v3H2z" />
    </svg>
  );
}

export function Showcase() {
  const [language, setLanguage] = useState("All");
  const showToast = useToast();

  return (
    <main className="mx-auto flex max-w-content-max flex-col gap-8 py-8">
      <h1 className="px-5 font-display text-mobile-title md:text-page-title">Components</h1>

      <Section name="Button">
        <Button>Save card and pledge</Button>
        <Button variant="secondary">Add to calendar</Button>
        <Button variant="outline">Pre-save</Button>
        <Button variant="amber-outline">Copy invite</Button>
        <Button variant="danger">Cancel transfer</Button>
        <Button variant="secondary" small>
          Export CSV
        </Button>
        <Button disabled>Primary, disabled</Button>
        <Button variant="secondary" disabled>
          Secondary, disabled
        </Button>
        <Button variant="outline" href="#link">
          Link as a button
        </Button>
      </Section>

      <Section name="Card">
        <Card className="w-[334px] max-w-full">
          <div className="font-display text-film-title leading-[normal]">How the pledge works</div>
          <p className="mt-2 text-text-muted">
            We save your card today. You&apos;re charged only if the screening is booked.
          </p>
        </Card>
        <Card highlight className="w-[334px] max-w-full">
          <div className="font-display text-[17px] leading-[normal] font-bold">
            Bring it to Birmingham
          </div>
          <p className="mt-2">40 more pledges takes Birmingham to a 90% chance.</p>
        </Card>
        <Card desktop className="w-[334px] max-w-full">
          <div className="font-display text-card-title">Desktop padding</div>
          <p className="mt-2 text-text-muted">20px instead of 16px.</p>
        </Card>
      </Section>

      <Section name="Chip">
        {languages.map((name) => (
          <Chip key={name} pressed={name === language} onClick={() => setLanguage(name)}>
            {name}
          </Chip>
        ))}
      </Section>

      <Section name="Notice">
        <div className="flex w-[420px] max-w-full flex-col gap-2.5">
          <Notice kind="success">Birmingham reached 150. The screening is booked.</Notice>
          <Notice kind="info">Your QR code stops working while the transfer is pending.</Notice>
          <Notice kind="attention">The prices below are examples, not decided prices.</Notice>
          <Notice kind="danger">
            The split adds up to more than the ticket. Lower one share.
          </Notice>
        </div>
      </Section>

      <Section name="ProgressBar">
        <div className="w-[340px] max-w-full">
          <ProgressBar label="Pledges" value={93} max={150} />
          <div className="mt-2.5 flex justify-between">
            <span>
              <b className="text-amber">93</b> of 150 fans pledged
            </span>
            <span className="text-text-muted">57 to go</span>
          </div>
        </div>
        <div className="w-[340px] max-w-full">
          <div className="mb-1.5 text-small">410 to 520 tickets</div>
          <ProgressBar
            label="Pledged tickets"
            value={151}
            max={520}
            band={{ from: 410, to: 520 }}
            small
          />
          <div className="mt-1.5 text-caption leading-[1.5] font-normal text-text-muted">
            Amber: pledged with saved cards. Darker: forecast range.
          </div>
        </div>
        <div className="w-[340px] max-w-full">
          <ProgressBar label="Pledges, none yet" value={0} max={150} />
          <div className="mt-2.5">0 of 150 fans pledged</div>
        </div>
        <div className="w-[340px] max-w-full">
          <ProgressBar label="Pledges, past the target" value={162} max={150} />
          <div className="mt-2.5">162 of 150 fans pledged</div>
        </div>
      </Section>

      <Section name="StatTile">
        <div className="grid w-full grid-cols-[repeat(auto-fit,minmax(220px,1fr))] gap-4">
          <StatTile
            label="Predicted UK opening"
            value="2,050 to 2,750"
            note="8 in 10 chance it lands here"
          />
          <StatTile label="Already committed" value="612 seats" note="Saved cards in 5 cities" />
          <StatTile label="Confidence" value="Medium" note="Range narrows near release" />
        </div>
      </Section>

      <Section name="Switch">
        <SwitchCard name="Streaming alert" note="We message you when it reaches a UK service." on />
        <SwitchCard name="Use booking credit" note="Pays the booking fee" on={false} />
        <SwitchCard name="Trailer views" note="Check before use" on={false} disabled />
        <SwitchCard name="Search interest" note="Check before use" on disabled />
      </Section>

      <Section name="Ticket">
        <div className="w-[340px] max-w-full">
          <Ticket
            filmTitle="[FILM TITLE ONE]"
            date="Fri 18 Dec"
            time="7:30 pm"
            cinema="[CINEMA NAME]"
            seats="2 · Screen 4"
            qr={<SampleQr />}
            instruction="Show this at the door. It checks you in and earns your Day One Family badge."
          />
        </div>
      </Section>

      <Section name="Toast">
        <Toast>Invite link copied</Toast>
        <Toast>Ticket sent on WhatsApp</Toast>
        <Button variant="secondary" onClick={() => showToast("Invite link copied")}>
          Show a toast
        </Button>
      </Section>

      <Section name="Input">
        <Input
          className="w-[300px]"
          label="Friend's WhatsApp number"
          type="tel"
          placeholder="+44 7700 900218"
          hint="We only message them about this ticket."
        />
        <Input
          className="w-[300px]"
          label="Code"
          inputMode="numeric"
          autoComplete="one-time-code"
          defaultValue="4812"
          error="That code didn't match. Check WhatsApp for the newest one."
        />
        <Input className="w-[300px]" label="City" defaultValue="Birmingham, UK" />
      </Section>

      <Section name="BottomNav">
        <BottomNav className="w-[390px] max-w-full" hrefs={navHrefs} current="discover" />
        <BottomNav className="w-[390px] max-w-full" hrefs={navHrefs} current="myFilms" />
        <BottomNav className="w-[390px] max-w-full" hrefs={navHrefs} current="tickets" />
        <div dir="rtl" className="w-[390px] max-w-full">
          <BottomNav hrefs={navHrefs} current="myFilms" />
        </div>
      </Section>

      <Section name="DesktopHeader">
        {[3, 0].map((count) => (
          <div key={count} className="w-full">
            <DesktopHeader
              homeHref="#home"
              role="for distributors"
              items={[
                { label: "Demand", href: "#demand" },
                { label: "Forecast", href: "#forecast" },
                { label: "Campaigns", href: "#campaigns" },
                { label: "Screenings", href: "#screenings" },
                { label: "Billing", href: "#billing" },
              ]}
              currentHref="#forecast"
              inbox={{ href: "#inbox", count }}
              organisation={{ label: "[DISTRIBUTOR NAME] · Settings", href: "#settings" }}
            />
          </div>
        ))}
      </Section>

      <Section name="Fonts">
        <div>
          <div className="font-display text-mobile-title">Pledge your seats in Birmingham</div>
          <p>If the target is missed, nothing is charged and your card is removed.</p>
        </div>
        <div lang="ur" dir="rtl">
          <div className="font-urdu-display text-urdu-heading">میری فلمیں</div>
          <p className="font-urdu text-urdu-body">ہدف پورا نہ ہوا تو کچھ نہیں لیا جائے گا۔</p>
        </div>
      </Section>
    </main>
  );
}
