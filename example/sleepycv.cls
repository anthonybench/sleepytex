% sleepycv: a one-page CV class with a sidebar and swappable color themes.
% Derived from fortysecondscv by René Wirnata (MIT License):
% https://github.com/PandaScience/FortySecondsCV
\NeedsTeXFormat{LaTeX2e}
\ProvidesClass{sleepycv}[2026/12/11 CV class with color themes]

%% load some required packages first
% for easy color definitions; provides \definecolor; load before background pkg
\RequirePackage{xcolor}
% for positioning text within the side column
\RequirePackage[absolute,overlay]{textpos}
% provides \ifnumgreater{<int expr.>}{<int expr.>}{<true>}{<false>} and
% \apptocmd{<command>}{<code>}{<success>}{<failure>}
\RequirePackage{etoolbox}
% enable simple math like +/- etc. on lengths
\RequirePackage{calc}
% change page margins
\RequirePackage[
    nohead,
    nofoot,
    nomarginpar,
]{geometry}


%═══════════════════════════════════════════════════════════════════════════
%  COLOR THEMES: every color comes from one theme file in themes/.
%
%  Select a theme in main.tex with \colortheme{<name>}. Without one, origin is
%  used. Every theme defines the same color names, each commented with what it
%  colors. To make a new theme, copy a file in themes/ and change its values.
%═══════════════════════════════════════════════════════════════════════════
\newif\ifcolorthemeloaded
\newcommand{\colortheme}[1]{\input{themes/#1.tex}\colorthemeloadedtrue}
% glyph for unfilled skill dots; a theme may override it (see monochrome)
\newcommand{\skillDotEmptySymbol}{\faCircle}
\AtBeginDocument{%
    \ifcolorthemeloaded\else\colortheme{origin}\fi
    % make bodyText LaTeX's default color, so \normalcolor (table cells,
    % boxes, the output routine) resets to it instead of black
    \color{bodyText}\let\default@color\current@color
}

% set page margins
\newlength\sidebarwidth
\newlength\topbottommargin
\newlength\leftrightmargin
\newlength\sidebartextwidth
\setlength{\sidebarwidth}{0.34\paperwidth}
\setlength{\topbottommargin}{0.02\paperheight}
\setlength{\leftrightmargin}{0.02\paperwidth}

% profile picture settings
\newlength\profilepicsize
\setlength{\profilepicsize}{0.7\sidebarwidth}

% pass class options (e.g. a4paper) to base class and load it
\DeclareOption*{\PassOptionsToClass{\CurrentOption}{article}}
\ProcessOptions\relax
\LoadClass{article}

% compute "inner" margin of sidebar automatically
\setlength{\sidebartextwidth}{\sidebarwidth - 2\leftrightmargin}

% let geometry package perform the changes;
% must come after loading the base class to prevent overwriting
\geometry{
    top=\topbottommargin,
    bottom=\topbottommargin,
    left=\sidebarwidth + \leftrightmargin,
    right=\leftrightmargin,
}

% font configuration
\RequirePackage[sfdefault]{ClearSans}

% use as workaround for spacing problem when TikZ picture is not in paragraph;
% details: https://tex.stackexchange.com/a/435790
\RequirePackage{background}

% for easy section style definitions
\RequirePackage{titlesec}

% loads graphicx, provides align=c option for vertical alignment w.r.t. text
\RequirePackage{graphbox}

% provides X column type for automatic length calculations
\RequirePackage{tabularx}

% pictures, icons and drawings
\RequirePackage{fontawesome}
\RequirePackage{tikz}

% provides \xrfill for horizontal rules
\RequirePackage{xhfill}

% enable links
\RequirePackage[hidelinks]{hyperref}

% remove headers and footers
\pagestyle{empty}

% globally disable paragraph indentation
\setlength{\parindent}{0pt}

% creates a rule after some text using remaining line width
% usage: \xrfill[<raise>]{<width>}
\newcommand*{\sectionline}[1]{#1~\xrfill[.5ex]{1pt}[sidebarHeading]}

% section style for cv table headings in right column
% \titleformat{<command>}[<shape>]{<format>}{<label>}{<sep>}{<before>}[<after>]
\newcommand*{\cvsection}[1]{\section*{#1}}
\titleformat{\section}
    {\color{sectionHeading}\normalfont\bfseries\LARGE}{}{0pt}{}
\titlespacing*{\section}{0pt}{1.5ex}{1ex}

% abuse subsubsection as profilesection in left column
\newcommand*{\profilesection}[1]{\subsubsection*{#1}}
\titleformat{\subsubsection}
    {\color{sidebarHeading}\normalfont\huge}{}{0pt}{\color{sidebarHeading}\sectionline}
% set spaces before and after profilesections: <left><before><after>
% "starred version kills the indentation of the paragraph following the title"
\titlespacing*{\subsubsection}{0pt}{1ex}{1ex}

% mandatory personal information
\newcommand*{\cvname}[1]{\renewcommand{\cvname}{#1}}

% profile picture (optional)
\newcommand{\plotprofilepicture}{}
\newcommand*{\cvprofilepic}[1]{
    \renewcommand{\cvprofilepic}{#1}
    \renewcommand{\plotprofilepicture}{\profileroundedcorners}
}

% personal information item; \personal{<icon>}{<text>}
\newcommand*{\personal}[2]{
    \circleicon{#1} & {#2}\\
}

% other personal information as macro that can be used later. Usage:
% \cvcustomdata{<Icon>}{<Text>}
% icon can be taken from FontAwesome for example
\newcommand{\personaldata}{}
\newcommand*{\cvcustomdata}[2]{
    \apptocmd{\personaldata}{\personal{#1}{#2}}{}{}
}

% useful shortcuts; link commands take {<url>}{<display text>}
% NOTE: we use href instead of url so user can decide textformatting since url
% automatically uses \texttt{} as format for the url
\newcommand*{\cvlinkedin}[2]{\cvcustomdata{\faLinkedin}{\href{#1}{#2}}}
\newcommand*{\cvgithub}[2]{\cvcustomdata{\faGithub}{\href{#1}{#2}}}
\newcommand*{\cvaddress}[1]{\cvcustomdata{\faEnvelope}{#1}}
\newcommand*{\cvphone}[1]{\cvcustomdata{\faPhone}{#1}}
\newcommand*{\cvpersonal}[2]{\cvcustomdata{\faGlobe}{\href{#1}{#2}}}

% Spacing
\newcommand{\nameandjob}{
    {\Huge\color{nameText}\cvname}\par
    \setlength{\parskip}{1ex}
}

\newcommand{\profileroundedcorners}{
    \begin{figure}\centering
        % see TikZ/pgf v3.1.1 manual §2.11 (clipping), §14.5 (rounded corners),
        % §12 (scopes), §13.2 (coordinate systems)
        \begin{tikzpicture}[x=\profilepicsize, y=\profilepicsize]
            \begin{scope}
            \path[clip]
                (0, 0) [sharp corners] --
                (0, 1) [rounded corners=0.15\sidebartextwidth] --
                (1, 1) [sharp corners] --
                (1, 0) [rounded corners=0.15\sidebartextwidth] -- cycle;
            \node[anchor=south west, inner sep=0pt] (profilepic) at (0, 0)
                {\includegraphics[width=\profilepicsize]{\cvprofilepic}};
            \end{scope}
            \begin{scope}
            \draw	[line width=0.02\sidebartextwidth, color=portraitBorder]
                (0, 0) [sharp corners] --
                (0, 1) [rounded corners=0.15\sidebartextwidth] --
                (1, 1) [sharp corners] --
                (1, 0) [rounded corners=0.15\sidebartextwidth] -- cycle;
            \end{scope}


        \end{tikzpicture}
    \end{figure}
}

% table with 2 columns for icons and text
% \icontable{<width 1st column>}{<space between columns>}{<arraystretch>}
\newenvironment{icontable}[3][1]
{
    \renewcommand{\arraystretch}{#1}% increase linespacing in tables; default=1
    \tabularx{\sidebartextwidth}{m{#2} @{\hskip #3} X}
}{
    \endtabularx
}

% icon style for personal information
\newcommand*\circleicon[1]{
    \tikz[baseline = (char.base)]{
        \node[
            shape=circle,
            draw,
            inner sep=1pt,
            fill=contactIconFill,
            contactIconRing,
            text=contactIconGlyph,
            minimum size=\hsize
        ] (char) {#1};
    }
}

% uniform icon style for all skill icons, e.g. flags or fontawesome icons
\newcommand{\cvicon}[1]{\makebox[1em]{\color{skillIcon} #1}}
\newcommand{\flag}[1]{\includegraphics[align=c, width=2em]{#1}}
\newcommand{\cad}[1]{\includegraphics[align=c, width=3em]{#1}}

% \pointskill[<indent>]{<icon>}{<description>}{<points>}[<maxpoints>] creates
% | [indent] [icon]  description  \hfill  ● ● ● ○ ○ |
% -- inspired by arravc.cls by LianTze Lim: https://github.com/liantze/AltaCV
\NewDocumentCommand{\pointskill}{ O{0em} m m m O{5} }{
    \hspace{#1} \cvicon{#2} ~ #3 \hfill
    \foreach \x in {1,...,#5}{
        \space
        {\ifnumgreater{\x}{#4}{\color{skillDotEmpty}\def\skilldot{\skillDotEmptySymbol}}{\color{skillDotFilled}\def\skilldot{\faCircle}}% from etoolbox
        % don't use totalheight; see https://tex.stackexchange.com/a/41014
        \raisebox{0.5\height-0.4ex}{\scriptsize\skilldot}
        }
    }\par
}

% \skill[<indent>]{<icon>}{<description>} creates in sidebar
% | [indent] [icon]  some longer skill description  |
\newcommand{\skill}[3][0em]{
    \hspace{#1} \cvicon{#2} ~ \parbox{\linewidth-#1-2.5em}{#3} \hfill \par
}

% footer; \cvsignature{<url of the resume source>}
\newcommand{\cvsignature}[1]{
    \vfill
    {\large\bfseries\color{footerText}{Updated: \textit{\today}} \hfill \href{#1}{View \textit{LaTeX} source}}%
}

% page background; skipped when it is plain white, since PDF pages are white
\newcommand{\plotpagebackground}{%
    \extractcolorspecs{pageBackground}{\pagebg@model}{\pagebg@spec}%
    \convertcolorspec{\pagebg@model}{\pagebg@spec}{rgb}\pagebg@rgb
    \ifdefstring{\pagebg@rgb}{1,1,1}{}{%
        \node[
            rectangle,
            fill=pageBackground,
            anchor=north west,
            minimum width=\paperwidth,
            minimum height=\paperheight,
            ]{};
    }%
}

% draw page and sidebar backgrounds on every page
\backgroundsetup{
    opacity=1,
    scale=1,
    angle=0,
    position=current page.north west,
    contents={
        \begin{tikzpicture}[remember picture, overlay]
        \plotpagebackground
        \node[
            rectangle,
            fill=sidebarBackground,
            anchor=north west,
            minimum width=\sidebarwidth,
            minimum height=\paperheight,
            ]{};
        \end{tikzpicture}
    }
}

% use textpos to position textblock within TikZ background; we have to use
% the starred version for absolute values here, b/c we use \pagewidth directly
% instead of \setlength{\TPHorizModule}{<dimen>}, which seems to be "absolute"
% as opposed to "relative" - strange but true.
\newenvironment{sidebar}
	{\begin{textblock*}{\sidebartextwidth}(\leftrightmargin, \topbottommargin)%
	 % inner group keeps the color reset inside the sidebar's box
	 \begingroup\color{sidebarText}}
	{\endgroup\end{textblock*}}

% provide user interface for easily adding new sections in side bar
% default: empty sidebar
\newcommand{\frontsidebar}{}
\newcommand{\addtofrontsidebar}[1]{\apptocmd{\frontsidebar}{#1}{}{}}

\newcommand{\makefrontsidebar}{
	\begin{sidebar}
		% most sidebar commands end with \par; increase space between them
		\setlength{\parskip}{1ex}

		% insert profile picture
		\plotprofilepicture
		\vspace{1ex}

		% name
		\nameandjob

		% personal information
		\vspace*{0.5em}
		\begin{icontable}[1.6]{1.7em}{0.4em}
			\personaldata
		\end{icontable}

		% user definitions
		\frontsidebar
	\end{sidebar}
}

% reduce space between table columns to minimum
\setlength{\tabcolsep}{0pt}

% cv list environment --> table, left aligned, width=textwidth
% tabular starred version adds space to make table as wide as \textwidth here
\newenvironment{cvtable}[1][1]{
    \renewcommand{\arraystretch}{#1}
    \begin{tabular*}{\textwidth}{@{\extracolsep{\fill}}ll}
}{
    \end{tabular*}
}

% | <logo>         <bold-title>  \hfill  <subtitle>  |
% |                <longer description>              |
\newcommand{\cvitem}[4]{
    \parbox[c]{0.17\textwidth}{\raggedright #1} &
    \parbox[c]{0.81\textwidth}{
        \parbox{\linewidth-\widthof{\footnotesize #3}-1em}{
            \raggedright \textbf{#2}
        } \hfill {\footnotesize#3} \\
        \textcolor{itemDescription}{#4}
    } \\
}

% certification table
\newlength{\certhpadding}
\newlength{\certvpadding}
\newcommand{\certpadding}[0]{\vspace{\certvpadding}\hspace{\certhpadding}}
\newcommand{\certcell}[2]{\certpadding\textbf{#1} - \textit{#2}\certpadding}
\setlength{\certhpadding}{0.08cm}
\setlength{\certvpadding}{0.05cm}
