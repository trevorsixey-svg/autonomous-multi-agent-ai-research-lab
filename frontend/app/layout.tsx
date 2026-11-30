import type { Metadata } from "next";
import type { ReactNode } from "react";
import "./globals.css";
export const metadata:Metadata={title:"Autonomous Research Lab | Evidence Intelligence",description:"A multi-agent research workspace for scholarly discovery, evidence traceability and citation auditing.",applicationName:"Autonomous Research Lab"};
export default function RootLayout({children}:{children:ReactNode}){return <html lang="en"><body>{children}</body></html>;}
