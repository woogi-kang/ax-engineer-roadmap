import { NotebookPen, Pen, User } from "lucide-react";
import styles from "./OrderSummary.module.css";

const ITEMS: [string, number, string, string, typeof Pen][] = [
  ["스프링노트", 3, "4500 * 3", "13500", NotebookPen],
  ["볼펜", 1, "5000", "5000", Pen],
];

/** 주문 내역. 합계를 셋이 똑같이 나눈 몫과 남는 돈을 막대로 보여 줘요. */
export default function OrderSummary() {
  return (
    <figure className={styles.receipt} role="img" aria-label="스프링노트 세 개 13500원과 볼펜 한 개 5000원을 더하면 18500원이에요. 셋이 6166원씩 나누면 2원이 남아요.">
      {ITEMS.map(([name, qty, how, price, Icon]) => (
        <div key={name} className={styles.item}>
          <span className={styles.icons}>{Array.from({ length: qty }, (_, i) => <Icon key={i} strokeWidth={1.8} />)}</span>
          <b>{name}</b>
          <span className={styles.how}>{how}</span>
          <span className={styles.price}>{price}</span>
        </div>
      ))}
      <div className={styles.sum}><b>합계</b><span>18500</span></div>
      <div className={styles.split}>
        {[1, 2, 3].map((n) => <span key={n}><User strokeWidth={1.8} />6166</span>)}
        <span className={styles.rest}>2</span>
      </div>
      <div className={styles.names}><span>한 사람 몫</span><span className={styles.left}>남는 돈</span></div>
    </figure>
  );
}
