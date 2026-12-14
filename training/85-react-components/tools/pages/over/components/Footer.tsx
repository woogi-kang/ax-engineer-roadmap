import Address from "./Address";
import Phone from "./Phone";

function Footer() {
  return (
    <footer className="mt-10 text-center text-sm text-amber-700">
      <Address /> · <Phone />
    </footer>
  );
}

export default Footer;
